import json
from pathlib import Path

import bamboo_test


def project(name, body, source_files):
    test = bamboo_test.context()
    source = test["work"] / name / "source"
    build = test["work"] / name / "build"
    source.mkdir(parents=True, exist_ok=True)
    (source / "CMakeLists.txt").write_text(
        f'''cmake_minimum_required(VERSION 3.31)
include("${{BAMBOO_TEST_SOURCE_DIR}}/integration/package/consumer/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    URL "${{BAMBOO_TEST_ARCHIVE}}"
    URL_HASH "SHA256=${{BAMBOO_TEST_ARCHIVE_SHA256}}"
)
bamboo_setup()
project(CudaCompilerOptions LANGUAGES CXX CUDA)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
file(WRITE "${{CMAKE_BINARY_DIR}}/cuda-host-compiler-id.txt" "${{CMAKE_CUDA_HOST_COMPILER_ID}}")
{body}
''',
        encoding="utf-8",
    )
    for filename, content in source_files.items():
        (source / filename).write_text(content, encoding="utf-8")
    return source, build


def command_map(build):
    entries = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    return {Path(item["file"]).name: " ".join(item.get("arguments", [item.get("command", "")])) for item in entries}


def configured_target(name, text, features):
    feature_args = f" FEATURES {features}" if features else ""
    body = f"add_library(probe STATIC probe.cu)\nbamboo_configure_target(probe{feature_args})\n"
    source, build = project(name, body, {"probe.cu": text})
    bamboo_test.configure(source, build)
    return build


def main():
    test = bamboo_test.context()
    if not test["cuda"]:
        raise AssertionError("This case requires the configured NVCC compiler.")
    bamboo_test.make_archive()

    route_body = '''
bamboo_configure_project()
add_library(mixed STATIC mixed.cpp kernel.cu)
bamboo_configure_target(mixed)
bamboo_compile_options(mixed PRIVATE
    MSVC /DBAMBOO_DIRECT_CXX
    GCC -DBAMBOO_DIRECT_CXX
    CLANG -DBAMBOO_DIRECT_CXX
    NVCC -DBAMBOO_DIRECT_NVCC
    NVCC_HOST_MSVC /DBAMBOO_NVCC_HOST_MSVC
    NVCC_HOST_GCC -DBAMBOO_NVCC_HOST_GCC
)
'''
    source, build = project(
        "routing",
        route_body,
        {
            "mixed.cpp": "int mixed_value() { return 0; }\n",
            "kernel.cu": "__global__ void marker_kernel() {}\n",
        },
    )
    bamboo_test.configure(source, build)
    route_result = bamboo_test.build(build)
    commands = command_map(build)
    host_id = (build / "cuda-host-compiler-id.txt").read_text(encoding="utf-8")
    if "BAMBOO_DIRECT_CXX" not in commands["mixed.cpp"] or "BAMBOO_DIRECT_NVCC" in commands["mixed.cpp"]:
        raise AssertionError(f"C++ selector did not stay on the direct C++ compile: {commands['mixed.cpp']}")
    if "BAMBOO_DIRECT_NVCC" not in commands["kernel.cu"] or "BAMBOO_DIRECT_CXX" in commands["kernel.cu"]:
        raise AssertionError(f"NVCC selector did not stay on the CUDA compile: {commands['kernel.cu']}")
    if host_id == "MSVC":
        host_marker = "BAMBOO_NVCC_HOST_MSVC"
    elif host_id == "GNU":
        host_marker = "BAMBOO_NVCC_HOST_GCC"
    else:
        raise AssertionError(f"Unsupported NVCC host compiler identity '{host_id}'.")
    if "-Xcompiler" not in commands["kernel.cu"] or host_marker not in commands["kernel.cu"]:
        raise AssertionError(f"NVCC host selector was not forwarded through -Xcompiler: {commands['kernel.cu']}")
    other_host_marker = "BAMBOO_NVCC_HOST_GCC" if host_id == "MSVC" else "BAMBOO_NVCC_HOST_MSVC"
    if other_host_marker in commands["kernel.cu"]:
        raise AssertionError(f"The nonmatching NVCC host selector reached the command: {commands['kernel.cu']}")

    launch_warning = "__global__ void launch_warning() {}\nvoid launch() { launch_warning<<<1, 1>>>(); }\n"
    launch_build = configured_target("launch-warning", launch_warning, "warnings")
    launch_result = bamboo_test.build(launch_build)
    launch_log = launch_result.stdout + launch_result.stderr
    if "#20198" not in launch_log:
        raise AssertionError(f"Expected NVCC default-stream diagnostic #20198 was absent:\n{launch_log}")

    launch_error_build = configured_target("launch-error", launch_warning, "warnings warnings-as-errors")
    launch_error_result = bamboo_test.expect_failure(
        "Escalate the NVCC default-stream warning",
        [test["cmake"], "--build", str(launch_error_build), "--parallel", "1"],
        "#20198",
    )
    launch_error_log = launch_error_result.stdout + launch_error_result.stderr

    host_warning = "int host_warning(int unused) { return 1; }\n"
    host_build = configured_target("host-warning", host_warning, "warnings")
    host_result = bamboo_test.build(host_build)
    host_log = host_result.stdout + host_result.stderr
    host_diagnostic = "C4100" if host_id == "MSVC" else "unused parameter"
    if host_diagnostic.lower() not in host_log.lower():
        raise AssertionError(f"Expected host compiler diagnostic '{host_diagnostic}' was absent:\n{host_log}")

    host_error_build = configured_target("host-error", host_warning, "warnings warnings-as-errors")
    host_error_result = bamboo_test.expect_failure(
        "Escalate the NVCC host warning",
        [test["cmake"], "--build", str(host_error_build), "--parallel", "1"],
        host_diagnostic,
    )

    control = "int host_control(int value) { return value; }\n__global__ void control_kernel() {}\nvoid control() { control_kernel<<<1, 1, 0, 0>>>(); }\n"
    control_build = configured_target("corrected-control", control, "warnings warnings-as-errors")
    control_result = bamboo_test.build(control_build)
    control_log = control_result.stdout + control_result.stderr
    if "#20198" in control_log or host_diagnostic.lower() in control_log.lower():
        raise AssertionError(f"Corrected CUDA control still emitted an escalated warning:\n{control_log}")

    versions = []
    for phase, command in (("cmake", [test["cmake"], "--version"]), ("nvcc", [test["cuda"], "--version"])):
        result = bamboo_test.run(f"Read {phase} version", command)
        versions.append(f"{phase}: {result.stdout}{result.stderr}")
    evidence = [
        f"NVCC host compiler ID: {host_id}",
        *versions,
        "Expected route: C++ selector only on mixed.cpp; NVCC and matching host selector only on kernel.cu.",
        f"mixed.cpp command: {commands['mixed.cpp']}",
        f"kernel.cu command: {commands['kernel.cu']}",
        f"route build: {route_result.stdout}{route_result.stderr}",
        "Expected diagnostic: NVCC #20198-D for omitted launch stream; observed in warnings mode.",
        f"launch warning: {launch_log}",
        f"launch escalation failure: {launch_error_log}",
        f"Expected host diagnostic: {host_diagnostic}; observed in warnings mode and escalation mode.",
        f"host warning: {host_log}",
        f"host escalation failure: {host_error_result.stdout}{host_error_result.stderr}",
        f"corrected control: {control_log}",
    ]
    (test["work"] / "compiler-options-evidence.txt").write_text("\n".join(evidence), encoding="utf-8")


if __name__ == "__main__":
    main()
