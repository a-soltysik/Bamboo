import os
from pathlib import Path
import shutil

import bamboo_setup_test
import bamboo_test


def main():
    test = bamboo_test.context()
    source = test["source"] / "integration" / "setup" / "consumer"
    build = test["work"] / "missing MSVC installation"
    env = bamboo_setup_test.plain_windows_environment()
    fake_program_files = test["work"] / "no Visual Studio installation"
    (fake_program_files / "Microsoft Visual Studio" / "Installer").mkdir(parents=True)
    env["ProgramFiles(x86)"] = str(fake_program_files)
    env["PATH"] = os.pathsep.join(
        part for part in env["PATH"].split(os.pathsep)
        if not (Path(part.strip('"')) / "vswhere.exe").is_file()
    )
    ninja = shutil.which("ninja", path=env["PATH"])
    if not ninja:
        raise AssertionError("Ninja is unavailable in the isolated missing-MSVC test environment.")
    args = [
        test["cmake"], "-S", source, "-B", build, "-G", "Ninja",
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_PACKAGE_SOURCE={test['package'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={Path(test['cpm_module']).as_posix() if test['cpm_module'] else ''}",
        f"-DCMAKE_MAKE_PROGRAM={ninja}",
        "-DCMAKE_FIND_USE_SYSTEM_ENVIRONMENT_PATH=OFF",
        "-DCMAKE_FIND_USE_CMAKE_SYSTEM_PATH=OFF",
    ]
    bamboo_setup_test.run_powershell(
        "missing-msvc", args, env, cwd=test["work"],
        expected_failure="Bamboo could not find vswhere.exe",
    )
    if (build / "bamboo-msvc-environment.cmake").exists():
        raise AssertionError("The missing-MSVC check wrote an environment file or selected a fallback compiler.")


if __name__ == "__main__":
    main()
