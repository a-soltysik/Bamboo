import os
from pathlib import Path
import shutil
import subprocess

import bamboo_test


def plain_windows_environment():
    env = os.environ.copy()
    for name in tuple(env):
        upper = name.upper()
        if upper in {
            "INCLUDE", "LIB", "LIBPATH", "VCINSTALLDIR", "VCTOOLSVERSION",
            "VCTOOLSINSTALLDIR", "VISUALSTUDIOVERSION", "VSINSTALLDIR",
            "WINDOWSSDKDIR", "WINDOWSSDKVERSION", "WINDOWSSDKLIBVERSION",
            "WINDOWSSDKBINPATH", "WINDOWSSDKVERBINPATH", "UNIVERSALCRTSDKDIR",
            "UCRTVERSION", "DEVENVDIR", "EXTENSIONSDKDIR",
        } or upper.startswith("VSCMD_") or upper.startswith("__VSCMD_"):
            env.pop(name, None)
    env.pop("CC", None)
    env.pop("CXX", None)
    env["PATH"] = os.pathsep.join(
        part.strip('"') for part in env.get("PATH", "").split(os.pathsep)
        if part and not (Path(part.strip('"')) / "cl.exe").is_file()
    )
    if shutil.which("cl.exe", path=env["PATH"]):
        raise AssertionError("Plain test environment still resolves cl.exe.")
    if env.get("VCToolsInstallDir"):
        raise AssertionError("Plain test environment still has VCToolsInstallDir.")
    return env


def run_powershell(phase, command, env, cwd=None, timeout=300, expected_failure=None):
    test = bamboo_test.context()
    cwd = Path(cwd or test["work"])
    script = cwd / f"{phase.replace(' ', '-')}.ps1"
    quote = lambda value: "'" + str(value).replace("'", "''") + "'"
    invocation = "& " + " ".join(quote(part) for part in command)
    script_text = (
        "$ErrorActionPreference = 'Stop'\n"
        "if (Get-Command cl.exe -ErrorAction SilentlyContinue) { throw 'cl.exe is available in this plain shell' }\n"
        "if ($env:VCToolsInstallDir) { throw 'VCToolsInstallDir is set in this plain shell' }\n"
        "Write-Output 'BAMBOO_PLAIN_SHELL=cl-absent;VCToolsInstallDir-unset'\n"
        f"{invocation}\n"
        "$result = $LASTEXITCODE\n"
    )
    script_text += "if ($result -eq 0) { exit 1 }\nexit 0\n" if expected_failure else "if ($result -ne 0) { exit $result }\n"
    script.write_text(script_text, encoding="utf-8")
    powershell = shutil.which("powershell.exe", path=env.get("PATH"))
    if not powershell:
        system_root = env.get("SystemRoot", r"C:\Windows")
        powershell = str(Path(system_root) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe")
    try:
        result = subprocess.run(
            [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
            cwd=cwd, env=env, text=True, encoding="utf-8", errors="replace",
            capture_output=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        bamboo_test._failure(phase, [powershell, "-NoProfile", "-File", script], cwd, f"exit 0 within {timeout}s", str(error), getattr(error, "stderr", "") or "")
    if result.returncode:
        bamboo_test._failure(phase, command, cwd, "exit 0 from a plain PowerShell process", f"exit {result.returncode}", (result.stdout or "") + (result.stderr or ""))
    if expected_failure and expected_failure not in ((result.stdout or "") + (result.stderr or "")):
        bamboo_test._failure(phase, command, cwd, f"failure containing {expected_failure!r}", "the expected diagnostic was not printed", (result.stdout or "") + (result.stderr or ""))
    return result


def run_initialized_command(phase, command, env, cwd=None, timeout=300):
    test = bamboo_test.context()
    cwd = Path(cwd or test["work"])
    command = [str(value) for value in command]
    if env.get("VCToolsInstallDir"):
        return bamboo_test.run(phase, command, cwd=cwd, timeout=timeout, env=env)
    program_files = env.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    vswhere = Path(program_files) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    found = subprocess.run(
        [str(vswhere), "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"],
        env=env, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=30,
    )
    if found.returncode:
        bamboo_test._failure(phase, [vswhere], cwd, "a Visual Studio installation path", f"exit {found.returncode}", found.stdout + found.stderr)
    command_file = cwd / f"{phase.replace(' ', '-')}.cmd"
    lines = [
        "@echo off",
        f'call "{Path(found.stdout.strip()) / "Common7" / "Tools" / "VsDevCmd.bat"}" -no_logo -arch=x64 -host_arch=x64 >nul',
        "if errorlevel 1 exit /b %errorlevel%",
        subprocess.list2cmdline(command),
        "exit /b %errorlevel%",
    ]
    command_file.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    command_processor = env.get("COMSPEC", str(Path(env.get("SystemRoot", r"C:\Windows")) / "System32" / "cmd.exe"))
    try:
        result = subprocess.run(
            [command_processor, "/d", "/c", str(command_file)], cwd=cwd, env=env,
            text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        bamboo_test._failure(phase, command, cwd, f"exit 0 within {timeout}s", str(error), getattr(error, "stderr", "") or "")
    if result.returncode:
        bamboo_test._failure(phase, command, cwd, "exit 0 from an initialized MSVC shell", f"exit {result.returncode}", (result.stdout or "") + (result.stderr or ""))
    return result
