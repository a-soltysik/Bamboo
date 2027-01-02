import argparse
import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import zipfile


def context():
    case = Path(os.environ["BAMBOO_TEST_CASE"])
    return {
        "case": case,
        "name": os.environ["BAMBOO_TEST_NAME"],
        "source": case.parents[2],
        "package": Path(os.environ["BAMBOO_TEST_PACKAGE_SOURCE"]),
        "work": Path(os.environ["BAMBOO_TEST_WORK_DIR"]),
        "generator": os.environ["BAMBOO_TEST_GENERATOR"],
        "platform": os.environ["BAMBOO_TEST_GENERATOR_PLATFORM"],
        "configuration": os.environ["BAMBOO_TEST_CONFIGURATION"],
        "cmake": os.environ["BAMBOO_TEST_CMAKE"],
        "ctest": os.environ["BAMBOO_TEST_CTEST"],
        "cxx": os.environ["BAMBOO_TEST_CXX_COMPILER"],
        "cuda": os.environ["BAMBOO_TEST_CUDA_COMPILER"],
        "cuda_host": os.environ["BAMBOO_TEST_CUDA_HOST_COMPILER"],
        "cuda_architectures": os.environ["BAMBOO_TEST_CUDA_ARCHITECTURES"],
        "cpm_module": os.environ["BAMBOO_TEST_CPM_MODULE"],
    }


def _show(command):
    command = [str(arg) for arg in command]
    return subprocess.list2cmdline(command) if os.name == "nt" else shlex.join(command)


def _output(result):
    return (result.stdout or "") + (result.stderr or "")


def _failure(phase, command, cwd, expected, actual, output):
    raise AssertionError(
        f"{phase}\nCommand: {_show(command)}\nWorking directory: {cwd}\n"
        f"Expected: {expected}\nActual: {actual}\nOutput:\n{output}"
    )


def run(phase, command, cwd=None, timeout=300, env=None):
    command = [str(arg) for arg in command]
    cwd = Path(cwd or context()["work"])
    try:
        result = subprocess.run(command, cwd=cwd, env=env, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        output = getattr(error, "stderr", "") or ""
        _failure(phase, command, cwd, f"exit 0 within {timeout}s", str(error), output)
    if result.returncode:
        _failure(phase, command, cwd, "exit 0", f"exit {result.returncode}", _output(result))
    return result


def expect_failure(phase, command, expected, cwd=None, timeout=300):
    command = [str(arg) for arg in command]
    cwd = Path(cwd or context()["work"])
    try:
        result = subprocess.run(command, cwd=cwd, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        output = getattr(error, "stderr", "") or ""
        _failure(phase, command, cwd, f"nonzero exit containing {expected!r}", str(error), output)
    output = _output(result)
    if result.returncode == 0:
        _failure(phase, command, cwd, f"nonzero exit containing {expected!r}", "exit 0", output)
    fragments = (expected,) if isinstance(expected, str) else tuple(expected)
    normalized_output = " ".join(output.split())
    missing = [fragment for fragment in fragments if " ".join(fragment.split()) not in normalized_output]
    if missing:
        _failure(phase, command, cwd, f"nonzero exit containing {fragments!r}", f"exit {result.returncode}; missing {missing!r}", output)
    return result


def configure_command(source, build, extra=(), compiler=True):
    test = context()
    command = [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]]
    if test["platform"]:
        command.extend(["-A", test["platform"]])
    command.extend([
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
    ])
    archive = os.environ.get("BAMBOO_TEST_ARCHIVE")
    digest = os.environ.get("BAMBOO_TEST_ARCHIVE_SHA256")
    if archive:
        command.extend([f"-DBAMBOO_TEST_ARCHIVE={Path(archive).as_posix()}", f"-DBAMBOO_TEST_ARCHIVE_SHA256={digest}"])
    if compiler:
        for name, value in (("CMAKE_CXX_COMPILER", test["cxx"]), ("CMAKE_CUDA_COMPILER", test["cuda"]), ("CMAKE_CUDA_HOST_COMPILER", test["cuda_host"]), ("CMAKE_CUDA_ARCHITECTURES", test["cuda_architectures"])):
            if value:
                command.append(f"-D{name}={value}")
        command.append(f"-DCMAKE_BUILD_TYPE={test['configuration']}")
    command.extend(str(arg) for arg in extra)
    return command


def configure(source, build, extra=(), compiler=True, env=None):
    return run(f"Configure {source}", configure_command(source, build, extra, compiler), env=env)


def build(build_dir, env=None):
    test = context()
    command = [test["cmake"], "--build", build_dir, "--parallel", "1"]
    if test["configuration"]:
        command.extend(["--config", test["configuration"]])
    return run(f"Build {build_dir}", command, env=env)


def ctest(build_dir):
    test = context()
    command = [test["ctest"], "--test-dir", build_dir, "--output-on-failure", "--no-tests=error"]
    if test["configuration"]:
        command.extend(["-C", test["configuration"]])
    return run(f"Run consumer tests in {build_dir}", command)


def list_tests(build_dir, filters=()):
    test = context()
    command = [test["ctest"], "--test-dir", build_dir, "--show-only=json-v1"]
    if test["configuration"]:
        command.extend(["-C", test["configuration"]])
    command.extend(filters)
    return run(f"List CTest cases in {build_dir}", command)


def make_archive():
    test = context()
    archive = test["work"] / "package archive" / "Bamboo.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    files = [test["package"] / name for name in ("CMakeLists.txt", "LICENSE", "README.md")]
    for folder in ("cmake", "scripts", "templates"):
        directory = test["package"] / folder
        if directory.exists():
            files.extend(path for path in directory.rglob("*") if path.is_file())
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as package:
        for path in sorted(files):
            if not path.is_file():
                raise AssertionError(f"Package archive input is missing: {path}")
            package.write(path, path.relative_to(test["package"]).as_posix())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    os.environ["BAMBOO_TEST_ARCHIVE"] = str(archive)
    os.environ["BAMBOO_TEST_ARCHIVE_SHA256"] = digest
    return archive, digest


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--package-source", required=True)
    parser.add_argument("--generator", required=True)
    parser.add_argument("--generator-platform", default="")
    parser.add_argument("--cmake", required=True)
    parser.add_argument("--ctest", required=True)
    parser.add_argument("--cxx-compiler", default="")
    parser.add_argument("--cuda-compiler", default="")
    parser.add_argument("--cuda-host-compiler", default="")
    parser.add_argument("--cuda-architectures", default="")
    parser.add_argument("--cpm-module", default="")
    args = parser.parse_args()
    case = Path(args.case).resolve()
    source = case.parents[2]
    name = ".".join(case.relative_to(source).with_suffix("").parts)
    root = Path.cwd() / "work"
    work = root / name
    root = root.resolve()
    work = work.resolve()
    if work == root or root not in work.parents:
        parser.error(f"refusing to reset work directory outside '{root}': '{work}'")
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    env = os.environ.copy()
    env.update({
        "BAMBOO_TEST_CASE": str(case),
        "BAMBOO_TEST_NAME": name,
        "BAMBOO_TEST_PACKAGE_SOURCE": str(Path(args.package_source).resolve()),
        "BAMBOO_TEST_WORK_DIR": str(work),
        "BAMBOO_TEST_GENERATOR": args.generator,
        "BAMBOO_TEST_GENERATOR_PLATFORM": args.generator_platform,
        "BAMBOO_TEST_CONFIGURATION": "Debug",
        "BAMBOO_TEST_CMAKE": args.cmake,
        "BAMBOO_TEST_CTEST": args.ctest,
        "BAMBOO_TEST_CXX_COMPILER": args.cxx_compiler,
        "BAMBOO_TEST_CUDA_COMPILER": args.cuda_compiler,
        "BAMBOO_TEST_CUDA_HOST_COMPILER": args.cuda_host_compiler,
        "BAMBOO_TEST_CUDA_ARCHITECTURES": args.cuda_architectures,
        "BAMBOO_TEST_CPM_MODULE": args.cpm_module,
    })
    support = str(Path(__file__).resolve().parent)
    env["PYTHONPATH"] = support + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    command = [sys.executable, env["BAMBOO_TEST_CASE"]]
    try:
        result = subprocess.run(command, cwd=work, env=env, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as error:
        result = None
        output = getattr(error, "stderr", "") or ""
        actual = str(error)
    else:
        output = _output(result)
        actual = f"exit {result.returncode}"
    if result is None or result.returncode:
        print(f"CTest case {name} failed\nCommand: {_show(command)}\nWorking directory: {work}\nExpected: exit 0 within 600s\nActual: {actual}\nOutput:\n{output}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_main())
