import callback_support as callbacks


def declarations():
    return "\n".join([
        "function(_validate_required target)",
        '    _bamboo_get_project_parameter("${PROJECT_SOURCE_DIR}" required path _path _configured)',
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "probe:required:${_configured}\\n")',
        '    if(NOT _configured)\n        message(FATAL_ERROR "Feature required is missing project parameter path.")\n    endif()',
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "validate:required:${target}\\n")',
        "endfunction()",
        "function(_apply_required target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:required:${target}\\n")',
        "endfunction()",
        callbacks.declaration("required", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_required", validate="_validate_required"),
    ])


def main():
    support = declarations()
    callbacks.configure("not-selected", support + "\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker)", [])
    callbacks.configure(
        "excluded-required-feature",
        support + "\nbamboo_configure_project(FEATURES required)\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker EXCLUDE_FEATURES required)",
        [],
    )
    callbacks.reject(
        "missing-effective-parameter",
        support + "\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker FEATURES required)",
        ["Feature required is missing project parameter path"],
        ["probe:required:0"],
    )
    callbacks.configure(
        "configured-parameter",
        support + "\n_bamboo_set_project_parameter(\"${PROJECT_SOURCE_DIR}\" required path ready)\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker FEATURES required)",
        ["probe:required:1", "validate:required:worker", "apply:required:worker"],
    )
    callbacks.reject(
        "child-does-not-inherit-parent-parameter",
        "\n".join([
            support,
            '_bamboo_set_project_parameter("${PROJECT_SOURCE_DIR}" required path parent-value)',
            "add_subdirectory(child)",
        ]),
        ["Feature required is missing project parameter path"],
        ["probe:required:0"],
        {"child/CMakeLists.txt": "project(Child LANGUAGES NONE)\nbamboo_configure_project(FEATURES required)\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker)\n"},
    )


if __name__ == "__main__":
    main()
