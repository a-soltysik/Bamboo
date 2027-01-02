import os
from pathlib import Path

import bamboo_setup_test
import bamboo_test


def compiler_info(build, language):
    compiler_file = next((build / "CMakeFiles").rglob(f"CMake{language}Compiler.cmake"))
    values = {}
    for line in compiler_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"set(CMAKE_{language}_COMPILER ") or line.startswith(f"set(CMAKE_{language}_COMPILER_ID ") or line.startswith(f"set(CMAKE_{language}_COMPILER_VERSION "):
            key, value = line[4:-1].split(" ", 1)
            values[key] = value.strip('"')
    return values


def main():
    test = bamboo_test.context()
    if not test["cuda"]:
        raise AssertionError("The Windows CUDA preset did not supply NVCC.")
    source = test["source"] / "integration" / "setup" / "consumer"
    build = test["work"] / "plain mixed cuda build"
    env = bamboo_setup_test.plain_windows_environment()
    values = [
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
        f"-DCMAKE_CUDA_COMPILER={test['cuda']}",
        f"-DCMAKE_CUDA_HOST_COMPILER={test['cuda_host'] or 'cl'}",
        f"-DCMAKE_CUDA_ARCHITECTURES={test['cuda_architectures'] or '89'}",
        "-DBAMBOO_SETUP_CUDA=ON",
        "-DBAMBOO_SETUP_REPEAT=ON",
        "-DCMAKE_BUILD_TYPE=Debug",
    ]
    configure = [test["cmake"], "-S", source, "-B", build, "-G", "Ninja", *values]
    configured = bamboo_setup_test.run_powershell("configure-mixed-cuda", configure, env, cwd=test["work"])
    built = bamboo_setup_test.run_powershell(
        "build-mixed-cuda", [test["cmake"], "--build", build, "--parallel", "1", "--verbose"],
        env, cwd=test["work"], timeout=900,
    )
    cxx = compiler_info(build, "CXX")
    cuda = compiler_info(build, "CUDA")
    if (build / "nested-setup-state.txt").read_text(encoding="utf-8") != "setup-called;launcher-preserved":
        raise AssertionError("Nested bamboo_setup() changed its local compiler launcher or failed to run.")
    if "MSVC" not in cxx["CMAKE_CXX_COMPILER_ID"].upper():
        raise AssertionError("The mixed consumer did not select MSVC for C++.")
    if "NVIDIA" not in cuda["CMAKE_CUDA_COMPILER_ID"].upper():
        raise AssertionError("The mixed consumer did not select NVCC.")
    log = built.stdout + built.stderr
    if "-dlink" not in log.lower() and "--device-link" not in log.lower():
        raise AssertionError(f"The mixed build log has no CUDA device-link command:\n{log}")
    if not (build / "setup-consumer.exe").is_file() or "setup-consumer.exe" not in log:
        raise AssertionError(f"The mixed build did not show the final executable link:\n{log}")
    versions = []
    for phase, command in (("cmake-version", [test["cmake"], "--version"]), ("ninja-version", ["ninja", "--version"]), ("nvcc-version", [test["cuda"], "--version"])):
        result = bamboo_setup_test.run_powershell(phase, command, env, cwd=test["work"])
        versions.append(f"{phase}: {result.stdout}{result.stderr}")
    evidence = [
        "shell=plain PowerShell; cl.exe absent; VCToolsInstallDir unset",
        f"generator={test['generator']}",
        f"CXX={cxx['CMAKE_CXX_COMPILER']} ({cxx['CMAKE_CXX_COMPILER_ID']} {cxx['CMAKE_CXX_COMPILER_VERSION']})",
        f"CUDA={cuda['CMAKE_CUDA_COMPILER']} ({cuda['CMAKE_CUDA_COMPILER_ID']} {cuda['CMAKE_CUDA_COMPILER_VERSION']})",
        *versions,
        configured.stdout,
        built.stdout,
        built.stderr,
    ]
    (test["work"] / "mixed-cuda-evidence.txt").write_text("\n".join(evidence), encoding="utf-8")


if __name__ == "__main__":
    main()
