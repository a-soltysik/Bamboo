import json
from pathlib import Path

import bamboo_test


def project(name, body, languages="C CXX"):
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
project(CompilerOptionsConsumer LANGUAGES {languages})
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
{body}
''',
        encoding="utf-8",
    )
    return source, build


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()

    invalid_calls = {
        "missing-visibility": ("bamboo_compile_options(subject GCC -DROUTE)", ["subject", "missing visibility", "PRIVATE", "PUBLIC", "INTERFACE"]),
        "invalid-visibility": ("bamboo_compile_options(subject LOCAL GCC -DROUTE)", ["subject", "visibility 'LOCAL'"]),
        "multiple-visibility": ("bamboo_compile_options(subject PRIVATE PUBLIC GCC -DROUTE)", ["subject", "multiple visibility"]),
        "unknown-selector": ("bamboo_compile_options(subject INTERFACE TYPO -DROUTE)", ["subject", "unknown compiler selector", "TYPO"]),
        "missing-target": ("bamboo_compile_options(absent INTERFACE GCC -DROUTE)", ["absent", "missing target"]),
    }
    for name, (call, expected) in invalid_calls.items():
        source, build = project(name, f"add_library(subject INTERFACE)\n{call}\n", languages="NONE")
        bamboo_test.expect_failure(
            f"Reject compiler options call {name}",
            bamboo_test.configure_command(source, build, compiler=False),
            expected,
        )

    routing = '''
if(CMAKE_CXX_COMPILER_ID STREQUAL "MSVC")
    set(_selector MSVC)
    set(_route_option /D)
    set(_invalid_option /bamboo-invalid-option)
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    set(_selector GCC)
    set(_route_option -D)
    set(_invalid_option -fbamboo-invalid-option)
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    set(_selector CLANG)
    set(_route_option -D)
    set(_invalid_option -fbamboo-invalid-option)
else()
    message(FATAL_ERROR "Unsupported C++ compiler '${CMAKE_CXX_COMPILER_ID}' in options test.")
endif()

add_library(private_lib STATIC private.cpp)
add_executable(private_consumer private-consumer.cpp)
target_link_libraries(private_consumer PRIVATE private_lib)
bamboo_compile_options(private_lib PRIVATE ${_selector} ${_route_option}BAMBOO_PRIVATE_MARKER)

add_library(public_lib STATIC public.cpp)
add_executable(public_consumer public-consumer.cpp)
target_link_libraries(public_consumer PRIVATE public_lib)
bamboo_compile_options(public_lib PUBLIC ${_selector} ${_route_option}BAMBOO_PUBLIC_MARKER)

add_library(interface_lib INTERFACE)
add_executable(interface_consumer interface-consumer.cpp)
target_link_libraries(interface_consumer PRIVATE interface_lib)
bamboo_compile_options(interface_lib INTERFACE ${_selector} ${_route_option}BAMBOO_INTERFACE_MARKER)

add_executable(unrelated unrelated.cpp)
add_executable(c_probe c-probe.c)
bamboo_compile_options(c_probe PRIVATE ${_selector} ${_route_option}BAMBOO_C_MARKER)
'''
    source, build = project("visibility", routing)
    (source / "private.cpp").write_text("int private_value() { return 0; }\n", encoding="utf-8")
    (source / "private-consumer.cpp").write_text("int private_value(); int main() { return private_value(); }\n", encoding="utf-8")
    (source / "public.cpp").write_text("int public_value() { return 0; }\n", encoding="utf-8")
    (source / "public-consumer.cpp").write_text("int public_value(); int main() { return public_value(); }\n", encoding="utf-8")
    (source / "interface-consumer.cpp").write_text("int main() { return 0; }\n", encoding="utf-8")
    (source / "unrelated.cpp").write_text("int main() { return 0; }\n", encoding="utf-8")
    (source / "c-probe.c").write_text("int main(void) { return 0; }\n", encoding="utf-8")
    bamboo_test.configure(source, build)
    bamboo_test.build(build)
    commands = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    by_file = {Path(item["file"]).name: " ".join(item.get("arguments", [item.get("command", "")])) for item in commands}

    for filename, marker, present in (
        ("private.cpp", "BAMBOO_PRIVATE_MARKER", True),
        ("private-consumer.cpp", "BAMBOO_PRIVATE_MARKER", False),
        ("public.cpp", "BAMBOO_PUBLIC_MARKER", True),
        ("public-consumer.cpp", "BAMBOO_PUBLIC_MARKER", True),
        ("interface-consumer.cpp", "BAMBOO_INTERFACE_MARKER", True),
        ("unrelated.cpp", "BAMBOO_PRIVATE_MARKER", False),
        ("c-probe.c", "BAMBOO_C_MARKER", False),
    ):
        if (marker in by_file[filename]) != present:
            raise AssertionError(f"{filename} did not have expected marker routing: {by_file[filename]}")

    invalid = '''
if(CMAKE_CXX_COMPILER_ID STREQUAL "MSVC")
    set(_selector MSVC)
    set(_invalid_option /source-charset:bad)
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    set(_selector GCC)
    set(_invalid_option -fbamboo-invalid-option)
else()
    set(_selector CLANG)
    set(_invalid_option -fbamboo-invalid-option)
endif()
add_executable(invalid-option invalid.cpp)
bamboo_compile_options(invalid-option PRIVATE ${_selector} ${_invalid_option})
'''
    source, build = project("invalid-raw-option", invalid, languages="CXX")
    (source / "invalid.cpp").write_text("int main() { return 0; }\n", encoding="utf-8")
    bamboo_test.configure(source, build)
    is_msvc = test["cxx"].lower().endswith("cl") or "cl.exe" in test["cxx"].lower()
    bamboo_test.expect_failure(
        "Forward invalid raw compiler option",
        [test["cmake"], "--build", str(build), "--parallel", "1"],
        "C3435" if is_msvc else "fbamboo-invalid-option",
    )
    invalid_entry = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))[0]
    invalid_command = " ".join(invalid_entry.get("arguments", [])) or invalid_entry.get("command", "")
    if "/source-charset:bad" not in invalid_command and "-fbamboo-invalid-option" not in invalid_command:
        raise AssertionError(f"The invalid raw option did not reach the selected compiler: {invalid_command}")


if __name__ == "__main__":
    main()
