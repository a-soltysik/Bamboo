import json
from pathlib import Path
import shutil

import bamboo_test


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    source = test["work"] / "mixed CUDA consumer"
    shutil.copytree(test["source"] / "integration" / "cuda" / "consumer", source)
    build = test["work"] / "mixed CUDA build"
    bamboo_test.configure(source, build, ("-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",))

    command = [test["cmake"], "--build", build, "--parallel", "1", "--verbose", "--config", test["configuration"]]
    result = bamboo_test.run("Build mixed C++/CUDA consumer", command)
    compile_commands = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    commands = {Path(entry["file"]).name.lower(): entry.get("command", " ".join(entry.get("arguments", []))) for entry in compile_commands}
    cxx_command = commands.get("main.cpp")
    cuda_command = commands.get("kernel.cu")
    if not cxx_command or not cuda_command:
        raise AssertionError("The compile database must contain both C++ and CUDA translation units.")

    cache = (build / "CMakeCache.txt").read_text(encoding="utf-8").splitlines()

    def cached(name):
        prefix = f"{name}:"
        for line in cache:
            if line.startswith(prefix):
                return line.split("=", 1)[1]
        raise AssertionError(f"CMake cache is missing {name}.")

    identities = dict(line.split("=", 1) for line in (build / "compiler-identities.txt").read_text(encoding="utf-8").splitlines())
    cxx_id = identities["CXX_ID"]
    cuda_id = identities["CUDA_ID"]
    if cxx_id not in ("GNU", "MSVC") or cuda_id != "NVIDIA":
        raise AssertionError(f"Unexpected compiler IDs: C++={cxx_id}, CUDA={cuda_id}.")
    if cached("CMAKE_CUDA_ARCHITECTURES") != "89" or cached("CMAKE_BUILD_TYPE") != "Debug":
        raise AssertionError("The CUDA architecture or default consumer build type is incorrect.")

    normalized_cuda = cuda_command.replace("\\", "/").lower()
    if "nvcc" not in normalized_cuda or "ccbin" not in normalized_cuda or not any(arch in normalized_cuda for arch in ("compute_89", "sm_89")):
        raise AssertionError(f"NVCC command does not show the selected compiler, host compiler, and architecture: {cuda_command}")
    has_cxx23 = any(flag in cxx_command.lower() for flag in ("/std:c++23", "/std:c++latest", "-std:c++23", "-std:c++latest")) if cxx_id == "MSVC" else "-std=c++23" in cxx_command.lower()
    has_cuda20 = any(flag in normalized_cuda for flag in ("-std=c++20", "--std=c++20"))
    if not has_cxx23 or not has_cuda20:
        raise AssertionError(f"Compiler commands do not show C++23 and CUDA C++20.\nC++: {cxx_command}\nCUDA: {cuda_command}")

    executable = build / ("mixed-cuda.exe" if cxx_id == "MSVC" else "mixed-cuda")
    if not executable.is_file():
        raise AssertionError(f"The mixed executable was not linked: {executable}")
    evidence = [
        f"C++ compiler: {identities['CXX_COMPILER']} ({cxx_id})",
        f"CUDA compiler: {identities['CUDA_COMPILER']} ({cuda_id})",
        f"CUDA host compiler: {identities['CUDA_HOST_COMPILER']}",
        f"CUDA architectures: {cached('CMAKE_CUDA_ARCHITECTURES')}",
        f"C++ command: {cxx_command}",
        f"CUDA command: {cuda_command}",
        f"Linked executable: {executable}",
        "Verbose build output:",
        result.stdout,
        result.stderr,
    ]
    (test["work"] / "cuda-smoke-evidence.txt").write_text("\n".join(evidence), encoding="utf-8")


if __name__ == "__main__":
    main()
