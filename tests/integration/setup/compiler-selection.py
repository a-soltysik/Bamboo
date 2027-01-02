import json
import os
from pathlib import Path
import shutil
import sys

import bamboo_setup_test
import bamboo_test


def resolve_selected_compiler(test, env):
    selected = test["cxx"]
    if not selected:
        raise AssertionError("The selected test preset did not provide a C++ compiler.")
    if os.name == "nt" and Path(selected).name.lower() in {"cl", "cl.exe"}:
        tools = env.get("VCToolsInstallDir")
        if not tools:
            vswhere = Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
            installation = bamboo_test.run("Find Visual Studio", [vswhere, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"]).stdout.strip()
            versions = sorted((Path(installation) / "VC" / "Tools" / "MSVC").iterdir())
            tools = str(versions[-1])
        compiler = Path(tools) / "bin" / "Hostx64" / "x64" / "cl.exe"
        if not compiler.is_file():
            raise AssertionError(f"The selected MSVC compiler is missing: {compiler}")
        return str(compiler)
    compiler = shutil.which(selected, path=env.get("PATH"))
    return compiler or selected


def compiler_info(build, language):
    compiler_file = next((build / "CMakeFiles").rglob(f"CMake{language}Compiler.cmake"))
    values = {}
    for line in compiler_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"set(CMAKE_{language}_COMPILER ") or line.startswith(f"set(CMAKE_{language}_COMPILER_ID "):
            key, value = line[4:-1].split(" ", 1)
            values[key] = value.strip('"')
    return values


def configure_build(test, source, build, compiler, extra=(), env=None, plain=False, language="CXX"):
    if plain:
        args = [
            test["cmake"], "-S", source, "-B", build, "-G", test["generator"],
            f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
            f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
            f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
            *extra,
        ]
        bamboo_setup_test.run_powershell("configure-selection", args, env, cwd=test["work"])
        bamboo_setup_test.run_powershell("build-selection", [test["cmake"], "--build", build, "--parallel", "1"], env, cwd=test["work"])
    else:
        bamboo_test.configure(source, build, extra=extra, compiler=False, env=env)
        bamboo_test.build(build, env=env)
    actual = Path(compiler_info(build, language)[f"CMAKE_{language}_COMPILER"])
    if os.name == "nt":
        if os.path.normcase(str(actual)) != os.path.normcase(str(Path(compiler))):
            raise AssertionError(f"CMake changed the selected compiler: expected {compiler}, got {actual}")
    elif actual.resolve() != Path(compiler).resolve():
        raise AssertionError(f"CMake changed the selected compiler: expected {compiler}, got {actual}")
    if (build / "nested-setup-state.txt").read_text(encoding="utf-8") != "setup-called;launcher-preserved":
        raise AssertionError("Nested bamboo_setup() changed its local compiler launcher or failed to run.")


def main():
    test = bamboo_test.context()
    source = test["source"] / "integration" / "setup" / "consumer"
    original_env = os.environ.copy()
    selected = resolve_selected_compiler(test, original_env)

    preset_build = test["work"] / "preset compiler selection"
    bamboo_test.configure(source, preset_build, extra=("-DBAMBOO_SETUP_REPEAT=ON",), compiler=True)
    bamboo_test.build(preset_build)
    if os.name == "nt":
        env_file = preset_build / "bamboo-msvc-environment.cmake"
        if not any(source in env_file.read_text(encoding="utf-8") for source in ("initialized-shell", "VsDevCmd")):
            raise AssertionError("Setup did not record the source of the MSVC environment.")

        initialized_build = test["work"] / "initialized shell control"
        initialized_args = [
            test["cmake"], "-S", source, "-B", initialized_build, "-G", test["generator"],
            f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
            f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
            f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
            f"-DCMAKE_CXX_COMPILER={test['cxx']}", "-DCMAKE_BUILD_TYPE=Debug",
        ]
        bamboo_setup_test.run_initialized_command("configure-initialized-shell", initialized_args, original_env, cwd=test["work"])
        bamboo_setup_test.run_initialized_command("build-initialized-shell", [test["cmake"], "--build", initialized_build, "--parallel", "1"], original_env, cwd=test["work"])
        if "initialized-shell" not in (initialized_build / "bamboo-msvc-environment.cmake").read_text(encoding="utf-8"):
            raise AssertionError("bamboo_setup() did not reuse an initialized MSVC shell.")

    plain_env = bamboo_setup_test.plain_windows_environment() if os.name == "nt" else original_env
    explicit_build = test["work"] / "explicit compiler path"
    explicit_env = dict(plain_env)
    explicit_launcher = test["work"] / "launcher path with spaces.py"
    shutil.copyfile(test["source"] / "integration" / "setup" / "consumer" / "recording-launcher.py", explicit_launcher)
    launcher_log = test["work"] / "explicit launcher.log"
    launcher_args = ["argument with spaces", "semi;colon"]
    explicit_env["BAMBOO_SETUP_LAUNCHER_LOG"] = str(launcher_log)
    explicit_env["BAMBOO_SETUP_LAUNCHER_ARGS"] = json.dumps(launcher_args)
    launcher = f"{sys.executable};{explicit_launcher};{launcher_args[0]};semi\\;colon"
    configure_build(
        test, source, explicit_build, selected,
        (f"-DCMAKE_CXX_COMPILER={selected}", f"-DCMAKE_CXX_COMPILER_LAUNCHER={launcher}", "-DCMAKE_BUILD_TYPE=Debug", "-DBAMBOO_SETUP_REPEAT=ON"),
        env=explicit_env, plain=os.name == "nt",
    )
    if not launcher_log.is_file() or f"toolchain-launcher:{json.dumps(launcher_args)}" not in launcher_log.read_text(encoding="utf-8"):
        raise AssertionError("bamboo_setup() changed the existing compiler launcher arguments or failed to preserve the launcher.")

    cxx_env = dict(plain_env)
    cxx_env["CXX"] = selected
    c_env_build = test["work"] / "CC environment compiler"
    c_selected = selected
    compiler_name = Path(selected).name
    if os.name != "nt" and compiler_name.startswith(("g++", "clang++")):
        c_selected = shutil.which("gcc" if compiler_name.startswith("g++") else "clang", path=plain_env.get("PATH")) or selected
    configure_build(test, source, c_env_build, c_selected, ("-DBAMBOO_SETUP_LANGUAGE=C", "-DCMAKE_BUILD_TYPE=Debug"), env={**plain_env, "CC": c_selected}, plain=os.name == "nt", language="C")

    cxx_env_build = test["work"] / "CXX environment compiler"
    configure_build(test, source, cxx_env_build, selected, ("-DCMAKE_BUILD_TYPE=Debug",), env=cxx_env, plain=os.name == "nt")

    gnu = shutil.which("g++", path=plain_env.get("PATH")) if os.name == "nt" else None
    gnu_evidence = "Windows explicit GNU compiler: unavailable"
    if gnu:
        gnu_build = test["work"] / "explicit GNU compiler"
        configure_build(
            test, source, gnu_build, gnu,
            (f"-DCMAKE_CXX_COMPILER={gnu}", "-DCMAKE_BUILD_TYPE=Debug"),
            env=plain_env, plain=True,
        )
        if (gnu_build / "bamboo-msvc-environment.cmake").exists():
            raise AssertionError("bamboo_setup initialized MSVC for an explicit GNU compiler.")
        gnu_evidence = f"Windows explicit GNU compiler: {gnu}; no MSVC environment file"
    (test["work"] / "compiler-selection-evidence.txt").write_text(gnu_evidence, encoding="utf-8")

    toolchain_build = test["work"] / "explicit toolchain file"
    toolchain = test["work"] / "selected-toolchain.cmake"
    recorder = test["source"] / "integration" / "setup" / "consumer" / "recording-launcher.py"
    launcher_log = test["work"] / "toolchain launcher.log"
    toolchain.write_text(
        f"set(CMAKE_CXX_COMPILER [[{selected}]])\n"
        f"set(CMAKE_CXX_COMPILER_LAUNCHER [[{sys.executable};{recorder}]])\n",
        encoding="utf-8",
    )
    toolchain_env = dict(original_env)
    toolchain_env["BAMBOO_SETUP_LAUNCHER_LOG"] = str(launcher_log)
    toolchain_args = [
        test["cmake"], "-S", source, "-B", toolchain_build, "-G", test["generator"],
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
        f"-DCMAKE_TOOLCHAIN_FILE={toolchain}", "-DCMAKE_BUILD_TYPE=Debug",
    ]
    if os.name == "nt":
        bamboo_setup_test.run_initialized_command("configure-toolchain", toolchain_args, toolchain_env, cwd=test["work"])
        bamboo_setup_test.run_initialized_command("build-toolchain", [test["cmake"], "--build", toolchain_build, "--parallel", "1"], toolchain_env, cwd=test["work"])
    else:
        bamboo_test.configure(source, toolchain_build, extra=(f"-DCMAKE_TOOLCHAIN_FILE={toolchain}", "-DCMAKE_BUILD_TYPE=Debug"), compiler=False, env=toolchain_env)
        bamboo_test.build(toolchain_build, env=toolchain_env)
    if not launcher_log.is_file() or "toolchain-launcher" not in launcher_log.read_text(encoding="utf-8"):
        raise AssertionError("bamboo_setup() replaced the launcher selected by the toolchain file.")
    if (toolchain_build / "bamboo-msvc-environment.cmake").exists():
        raise AssertionError("bamboo_setup() initialized MSVC despite an explicit toolchain file.")


if __name__ == "__main__":
    main()
