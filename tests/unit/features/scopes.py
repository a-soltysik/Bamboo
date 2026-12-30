import selection_support as selection


def feature_declarations():
    return "\n".join([
        selection.feature("both", "BOTH"),
        selection.feature("project", "PROJECT", types=None),
        selection.feature("target", "TARGET"),
        selection.feature("top", "TOP_LEVEL", types=None),
        selection.validate_registry(),
    ])


def main():
    selection.configure(
        "valid-project-and-target-scopes",
        "\n".join([
            feature_declarations(),
            "bamboo_configure_project(FEATURES both project top)",
            selection.project_effective(("project", "top")),
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker FEATURES target)",
            selection.effective("worker", ("both", "target")),
        ]),
    )
    selection.reject("project-target-scope", "\n".join([feature_declarations(), "bamboo_configure_project(FEATURES target)"]), ["project FEATURES", "target-only feature 'target'"])
    selection.reject("target-project-scope", "\n".join([feature_declarations(), "add_library(worker INTERFACE)", "bamboo_configure_target(worker FEATURES project)"]), ["target 'worker'", "PROJECT-scope feature 'project'"])
    selection.reject("target-project-exclusion", "\n".join([feature_declarations(), "add_library(worker INTERFACE)", "bamboo_configure_target(worker EXCLUDE_FEATURES project)"]), ["target 'worker'", "PROJECT-scope feature 'project'"])
    selection.reject("target-top-scope", "\n".join([feature_declarations(), "add_library(worker INTERFACE)", "bamboo_configure_target(worker FEATURES top)"]), ["target 'worker'", "TOP_LEVEL-scope feature 'top'"])
    selection.reject(
        "nested-top-scope",
        "\n".join([feature_declarations(), "add_subdirectory(child)"]),
        ["Nested project 'Child'", "top-level feature 'top'", "root project"],
        {"child/CMakeLists.txt": "project(Child LANGUAGES NONE)\nbamboo_configure_project(FEATURES top)\n"},
    )


if __name__ == "__main__":
    main()
