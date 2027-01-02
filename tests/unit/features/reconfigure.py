import bamboo_test
import callback_support as callbacks


def write_consumer(source, defaults, local, expected):
    body = "\n".join([
        'file(WRITE "${CMAKE_BINARY_DIR}/apply.log" "")',
        "function(_assert_run)",
        '    get_property(_finalized DIRECTORY "${PROJECT_SOURCE_DIR}" PROPERTY _BAMBOO_PROJECT_FINALIZED)',
        '    _bamboo_get_project_targets("${PROJECT_SOURCE_DIR}" _targets _targets_set)',
        '    _bamboo_get_target_effective_features(worker _effective)',
        '    if(NOT _finalized OR NOT _targets_set OR NOT _targets STREQUAL "worker" OR NOT "${_effective}" STREQUAL "${_expected}")',
        '        message(FATAL_ERROR "Reconfigure state is stale: finalized=${_finalized}; targets=${_targets}; features=${_effective}.")',
        "    endif()",
        '    if(DEFINED CACHE{_BAMBOO_PROJECT_DEFAULT_FEATURES} OR DEFINED CACHE{_BAMBOO_PROJECT_REGISTERED_TARGETS} OR DEFINED CACHE{_BAMBOO_TARGET_EFFECTIVE_FEATURES})',
        '        message(FATAL_ERROR "Bamboo state leaked into CMakeCache.txt.")',
        "    endif()",
        '    file(WRITE "${CMAKE_BINARY_DIR}/result.txt" "${_effective}")',
        "endfunction()",
        callbacks.declaration("a", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_a"),
        callbacks.declaration("b", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_b"),
        callbacks.declaration("c", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_c"),
        f"bamboo_configure_project(FEATURES {defaults})",
        "add_subdirectory(child)",
        'cmake_language(DEFER DIRECTORY "${PROJECT_SOURCE_DIR}" CALL _assert_run)',
        f'set(_expected "{expected}")',
    ])
    root = "\n".join([
        "project(Reconfigure LANGUAGES NONE)",
        'include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Features.cmake")',
        'include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Targets.cmake")',
        *[f'function(_apply_{feature} target)\n    file(APPEND "${{CMAKE_BINARY_DIR}}/apply.log" "{feature}:${{target}}\\n")\nendfunction()' for feature in ("a", "b", "c")],
        body,
    ])
    child = "add_library(worker INTERFACE)\nbamboo_configure_target(worker" + (f" FEATURES {local}" if local else "") + ")\n"
    (source / "CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.31)\n" + root, encoding="utf-8")
    child_dir = source / "child"
    child_dir.mkdir(parents=True, exist_ok=True)
    (child_dir / "CMakeLists.txt").write_text(child, encoding="utf-8")


def main():
    source, build = callbacks.project("same-build-tree", "")
    for defaults, local, expected, applied in (("a", "b", "a;b", ["a:worker", "b:worker"]), ("c", "", "c", ["c:worker"])):
        write_consumer(source, defaults, local, expected)
        bamboo_test.configure(source, build, compiler=False)
        result = (build / "result.txt").read_text(encoding="utf-8")
        actual = (build / "apply.log").read_text(encoding="utf-8").splitlines()
        if result != expected or actual != applied:
            raise AssertionError(f"Expected features {expected!r} and applications {applied!r}; got {result!r} and {actual!r}.")


if __name__ == "__main__":
    main()
