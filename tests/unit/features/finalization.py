import callback_support as callbacks
from pathlib import Path


def main():
    body = "\n".join([
        "function(_assert_root_finalized project)",
        '    get_property(_finalized DIRECTORY "${project}" PROPERTY _BAMBOO_PROJECT_FINALIZED)',
        '    get_property(_scheduled DIRECTORY "${project}" PROPERTY _BAMBOO_PROJECT_FINALIZATION_SCHEDULED)',
        '    _bamboo_get_project_targets("${project}" _targets _configured)',
        '    if(NOT _finalized OR NOT _scheduled OR NOT _configured OR NOT _targets STREQUAL "first_worker;second_worker")',
        '        message(FATAL_ERROR "Root project finalization missed sibling targets: ${_targets}.")',
        "    endif()",
        '    file(APPEND "${CMAKE_BINARY_DIR}/finalized.log" "${project}\\n")',
        "endfunction()",
        "add_subdirectory(first)",
        "add_subdirectory(second)",
        'cmake_language(DEFER DIRECTORY "${PROJECT_SOURCE_DIR}" CALL _assert_root_finalized "${PROJECT_SOURCE_DIR}")',
    ])
    children = {
        "first/CMakeLists.txt": "add_library(first_worker INTERFACE)\nbamboo_configure_target(first_worker)\n",
        "second/CMakeLists.txt": "add_library(second_worker INTERFACE)\nbamboo_configure_target(second_worker)\n",
    }
    _, build = callbacks.configure("first-target-in-subdirectory", body, [], children)
    finalizations = (build / "finalized.log").read_text(encoding="utf-8").splitlines()
    expected = str(build.parent / "source")
    if len(finalizations) != 1 or Path(finalizations[0]).resolve() != Path(expected).resolve():
        raise AssertionError(f"Expected one root finalization for {expected}, got {finalizations!r}.")


if __name__ == "__main__":
    main()
