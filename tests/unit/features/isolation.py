from pathlib import Path

import bamboo_test
import callback_support as callbacks


def main():
    root = "\n".join([
        "function(_assert_project_state project expected_default expected_targets expected_effective)",
        '    get_property(_finalized DIRECTORY "${project}" PROPERTY _BAMBOO_PROJECT_FINALIZED)',
        '    get_property(_scheduled DIRECTORY "${project}" PROPERTY _BAMBOO_PROJECT_FINALIZATION_SCHEDULED)',
        '    _bamboo_get_project_defaults("${project}" _defaults _default_set)',
        '    _bamboo_get_project_targets("${project}" _targets _targets_set)',
        '    _bamboo_get_target_effective_features("${expected_targets}" _effective)',
        '    if(NOT _finalized OR NOT _scheduled OR NOT _default_set OR NOT _targets_set OR NOT "${_defaults}" STREQUAL "${expected_default}" OR NOT "${_targets}" STREQUAL "${expected_targets}" OR NOT "${_effective}" STREQUAL "${expected_effective}")',
        '        message(FATAL_ERROR "Project state for ${project} is not isolated: defaults=${_defaults}; targets=${_targets}; effective=${_effective}.")',
        "    endif()",
        '    file(APPEND "${CMAKE_BINARY_DIR}/finalized.log" "${project}\\n")',
        "endfunction()",
        callbacks.declaration("a", types=["${_BAMBOO_ALL_TARGETS}"], apply="_bamboo_test_apply"),
        callbacks.declaration("b", types=["${_BAMBOO_ALL_TARGETS}"], apply="_bamboo_test_apply"),
        "bamboo_configure_project(FEATURES a)",
        "add_subdirectory(same-project)",
        "add_subdirectory(child-a)",
        "add_subdirectory(child-b)",
        'cmake_language(DEFER DIRECTORY "${PROJECT_SOURCE_DIR}" CALL _assert_project_state "${PROJECT_SOURCE_DIR}" "a" "same_worker" "a")',
    ])
    child_assert = 'cmake_language(DEFER DIRECTORY "${{PROJECT_SOURCE_DIR}}" CALL _assert_project_state "${{PROJECT_SOURCE_DIR}}" "{default}" "{target}" "{feature}")'
    children = {
        "same-project/CMakeLists.txt": "add_library(same_worker INTERFACE)\nbamboo_configure_target(same_worker)\n",
        "child-a/CMakeLists.txt": "\n".join([
            "project(SameName LANGUAGES NONE)",
            "bamboo_configure_project(FEATURES b)",
            "add_library(child_a_worker INTERFACE)",
            "bamboo_configure_target(child_a_worker)",
            child_assert.format(default="b", target="child_a_worker", feature="b"),
        ]),
        "child-b/CMakeLists.txt": "\n".join([
            "project(SameName LANGUAGES NONE)",
            "bamboo_configure_project(FEATURES a)",
            "add_library(child_b_worker INTERFACE)",
            "bamboo_configure_target(child_b_worker)",
            child_assert.format(default="a", target="child_b_worker", feature="a"),
        ]),
    }
    source, build = callbacks.project("project-isolation", root, children)
    bamboo_test.configure(source, build, compiler=False)
    actual = (build / "finalized.log").read_text(encoding="utf-8").splitlines()
    actual_paths = {Path(path).resolve() for path in actual}
    expected_paths = {path.resolve() for path in (source, source / "child-a", source / "child-b")}
    if actual_paths != expected_paths or len(actual) != 3:
        expected = sorted(str(path) for path in expected_paths)
        raise AssertionError(f"Expected one finalization per project {expected!r}, got {actual!r}.")


if __name__ == "__main__":
    main()
