import os
from pathlib import Path
import re

import bamboo_setup_test
import bamboo_test


def compiler_info(build, language):
    compiler_file = next((build / "CMakeFiles").rglob(f"CMake{language}Compiler.cmake"))
    values = {}
    prefix = f"set(CMAKE_{language}_COMPILER"
    for line in compiler_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(prefix) or line.startswith(f"set(CMAKE_{language}_COMPILER_ID"):
            key, value = line[4:-1].split(" ", 1)
            values[key] = value.strip('"')
    return compiler_file, values


def main():
    test = bamboo_test.context()
    source = test["source"] / "integration" / "setup" / "consumer"
    build = test["work"] / "plain shell build"
    env = bamboo_setup_test.plain_windows_environment()
    setup_values = [
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
        "-DBAMBOO_SETUP_REPEAT=ON",
        "-DCMAKE_BUILD_TYPE=Debug",
    ]
    configure = [test["cmake"], "-S", source, "-B", build, "-G", "Ninja", *setup_values]
    commands = []

    def run(phase, command, run_env=env):
        result = bamboo_setup_test.run_powershell(phase, command, run_env, cwd=test["work"])
        commands.append(f"{phase}: {' '.join(str(part) for part in command)}\n{result.stdout}{result.stderr}")
        return result

    run("configure", configure)
    compiler_file, compiler = compiler_info(build, "CXX")
    if "MSVC" not in compiler["CMAKE_CXX_COMPILER_ID"].upper():
        raise AssertionError(f"Plain shell selected a non-MSVC compiler: {compiler}")
    environment_file = build / "bamboo-msvc-environment.cmake"
    if not environment_file.is_file():
        raise AssertionError("bamboo_setup() did not write the build-local MSVC environment.")
    if (build / "nested-setup-state.txt").read_text(encoding="utf-8") != "setup-called;launcher-preserved":
        raise AssertionError("Nested bamboo_setup() changed its local compiler launcher or failed to run.")
    launcher_state = (build / "setup-launchers.txt").read_text(encoding="utf-8")
    if launcher_state.count("MsvcRun.cmake") != 3 or any(
        not any(line.startswith(f"{language}=") and line.count("MsvcRun.cmake") == 1 for line in launcher_state.splitlines())
        for language in ("C", "CXX", "CUDA")
    ):
        raise AssertionError(f"Repeated setup calls changed the compiler launcher chain: {launcher_state}")

    run("initial-build", [test["cmake"], "--build", build, "--parallel", "1"])
    marker = test["work"] / "refresh marker"
    marker.mkdir()
    refreshed_env = dict(env)
    refreshed_env["PATH"] = str(marker) + os.pathsep + refreshed_env["PATH"]
    run("reconfigure", configure, refreshed_env)
    environment_contents = environment_file.read_text(encoding="utf-8").replace("\\", "/").lower()
    if str(marker).replace("\\", "/").lower() not in environment_contents:
        raise AssertionError("Reconfiguration did not refresh the build-local MSVC environment file.")
    proof = marker / "verify-environment.cmake"
    proof_output = test["work"] / "refreshed-environment-used.txt"
    proof.write_text(
        'file(TO_CMAKE_PATH "$ENV{PATH}" _path)\n'
        f'string(FIND "${{_path}}" [[{marker.as_posix()}]] _found)\n'
        'if(_found EQUAL -1)\n  message(FATAL_ERROR "the refreshed PATH was not restored")\nendif()\n'
        f'file(WRITE [[{proof_output.as_posix()}]] "refreshed")\n',
        encoding="utf-8",
    )
    run("verify-refreshed-environment", [
        test["cmake"], f"-DBAMBOO_MSVC_ENVIRONMENT={environment_file}", "-P", test["package"] / "scripts" / "MsvcRun.cmake",
        "--", test["cmake"], "-P", proof,
    ], refreshed_env)
    if not proof_output.is_file() or proof_output.read_text(encoding="utf-8") != "refreshed":
        raise AssertionError("A separate build process did not use the refreshed MSVC environment.")
    run("clean", [test["cmake"], "--build", build, "--target", "clean"])
    run("clean-rebuild", [test["cmake"], "--build", build, "--parallel", "1"])
    noop = run("no-op-build", [test["cmake"], "--build", build, "--parallel", "1"])
    if re.search(r"\bBuilding (CXX|C) object\b", noop.stdout, re.IGNORECASE):
        raise AssertionError(f"The no-op build compiled the consumer again:\n{noop.stdout}")
    launcher = test["package"] / "scripts" / "MsvcRun.cmake"
    executable = build / "setup-consumer.exe"
    program = run("run-control", [test["cmake"], f"-DBAMBOO_MSVC_ENVIRONMENT={environment_file}", "-P", launcher, "--", executable])
    if "setup-ok" not in program.stdout:
        raise AssertionError(f"The C++ control did not print setup-ok:\n{program.stdout}{program.stderr}")

    versions = []
    for phase, command in (("cmake-version", [test["cmake"], "--version"]), ("ninja-version", ["ninja", "--version"])):
        result = run(phase, command)
        versions.append(result.stdout.strip())
    evidence = [
        "shell=plain PowerShell; cl.exe absent; VCToolsInstallDir unset",
        f"generator={test['generator']}",
        f"compiler={compiler['CMAKE_CXX_COMPILER']} ({compiler['CMAKE_CXX_COMPILER_ID']} {compiler['CMAKE_CXX_COMPILER_VERSION']})",
        *versions,
        *commands,
    ]
    (test["work"] / "setup-evidence.txt").write_text("\n".join(evidence), encoding="utf-8")


if __name__ == "__main__":
    main()
