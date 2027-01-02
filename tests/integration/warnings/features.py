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
project(WarningConsumer LANGUAGES {languages})
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
{body}
''',
        encoding="utf-8",
    )
    return source, build


def compile_commands(build):
    entries = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    return {Path(item["file"]).name: " ".join(item.get("arguments", [item.get("command", "")])) for item in entries}


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    inherited = '''
bamboo_configure_project(FEATURES warnings warnings-as-errors)
add_library(inherited STATIC inherited.cpp)
bamboo_configure_target(inherited EXCLUDE_FEATURES warnings-as-errors)
add_executable(inherited_consumer inherited-consumer.cpp)
target_link_libraries(inherited_consumer PRIVATE inherited)
add_library(unregistered STATIC unregistered.cpp)
add_library(mixed STATIC mixed-warning.cpp mixed-c-probe.c)
bamboo_configure_target(mixed EXCLUDE_FEATURES warnings-as-errors)
add_subdirectory(child)
'''
    source, build = project("inheritance", inherited)
    (source / "inherited.cpp").write_text("int inherited_value(int unused) { return 0; }\n", encoding="utf-8")
    (source / "inherited-consumer.cpp").write_text("int inherited_value(int); int main() { return inherited_value(0); }\n", encoding="utf-8")
    (source / "unregistered.cpp").write_text("int unregistered_value(int unused) { return 0; }\n", encoding="utf-8")
    (source / "mixed-warning.cpp").write_text("int mixed_value(int unused) { return 0; }\n", encoding="utf-8")
    (source / "mixed-c-probe.c").write_text("int c_probe(int unused) { return 0; }\n", encoding="utf-8")
    child = source / "child"
    child.mkdir()
    (child / "CMakeLists.txt").write_text(
        '''project(IndependentChild LANGUAGES CXX)
bamboo_configure_project(FEATURES warnings)
add_library(child_warning STATIC child.cpp)
bamboo_configure_target(child_warning)
''',
        encoding="utf-8",
    )
    (child / "child.cpp").write_text("int child_value(int unused) { return 0; }\n", encoding="utf-8")
    bamboo_test.configure(source, build)
    result = bamboo_test.build(build)
    log = result.stdout + result.stderr
    commands = compile_commands(build)

    if test["cxx"].lower().endswith("cl") or "cl.exe" in test["cxx"].lower():
        warning_marker, error_marker = "/W4", "/WX"
        diagnostic = "C4100"
    else:
        warning_marker, error_marker = "-Wall", "-Werror"
        diagnostic = "unused parameter"
    if diagnostic.lower() not in log.lower():
        raise AssertionError(f"The selected warning feature did not report its unused parameter diagnostic:\n{log}")
    for filename in ("inherited.cpp", "mixed-warning.cpp", "child.cpp"):
        command = commands[filename]
        if warning_marker not in command:
            raise AssertionError(f"{filename} did not inherit warnings: {command}")
        if error_marker in command:
            raise AssertionError(f"{filename} retained excluded or unselected escalation: {command}")
    for filename in ("inherited-consumer.cpp", "unregistered.cpp", "mixed-c-probe.c"):
        if warning_marker in commands[filename] or error_marker in commands[filename]:
            raise AssertionError(f"Bamboo warning flags leaked to {filename}: {commands[filename]}")

    strict = '''
bamboo_configure_project(FEATURES warnings warnings-as-errors)
add_library(strict STATIC strict.cpp)
bamboo_configure_target(strict)
'''
    source, build = project("both-features", strict, languages="CXX")
    (source / "strict.cpp").write_text("int strict_value(int unused) { return 0; }\n", encoding="utf-8")
    bamboo_test.configure(source, build)
    bamboo_test.expect_failure(
        "Escalate a Bamboo warning",
        [test["cmake"], "--build", str(build), "--parallel", "1"],
        [diagnostic, "error"],
    )

    if test["cxx"].lower().endswith("cl") or "cl.exe" in test["cxx"].lower():
        consumer_warning = '''
enum class Choice { first, second };
int consumer_warning(Choice value) {
    switch (value) { case Choice::first: return 0; }
    return 1;
}
'''
        consumer_flag = "/w14062"
        consumer_diagnostic = "C4062"
    else:
        consumer_warning = "float consumer_warning(float a, float b) { return a == b; }\n"
        consumer_flag = "-Wfloat-equal"
        consumer_diagnostic = "float-equal"
    escalation_only = f'''
add_library(escalation_only STATIC escalation-only.cpp)
target_compile_options(escalation_only PRIVATE {consumer_flag})
bamboo_configure_target(escalation_only FEATURES warnings-as-errors)
'''
    source, build = project("escalation-alone", escalation_only, languages="CXX")
    (source / "escalation-only.cpp").write_text(consumer_warning, encoding="utf-8")
    bamboo_test.configure(source, build)
    bamboo_test.expect_failure(
        "Escalate a consumer-enabled warning without the Bamboo warning set",
        [test["cmake"], "--build", str(build), "--parallel", "1"],
        consumer_diagnostic,
    )
    command = compile_commands(build)["escalation-only.cpp"]
    if error_marker not in command or warning_marker in command:
        raise AssertionError(f"Escalation alone changed the consumer warning set: {command}")

    misspelled = '''
add_library(misspelled STATIC misspelled.cpp)
bamboo_configure_target(misspelled FEATURES warnigns)
'''
    source, build = project("misspelled-feature", misspelled, languages="NONE")
    (source / "misspelled.cpp").write_text("int value() { return 0; }\n", encoding="utf-8")
    bamboo_test.expect_failure(
        "Reject a misspelled warning feature",
        bamboo_test.configure_command(source, build, compiler=False),
        ["misspelled", "warnigns", "unknown feature"],
    )


if __name__ == "__main__":
    main()
