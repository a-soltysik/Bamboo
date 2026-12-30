import selection_support as selection


def main():
    selection.configure(
        "project-configuration-optional",
        "\n".join([
            selection.feature("a"),
            "add_library(local INTERFACE)",
            "add_library(sibling INTERFACE)",
            "bamboo_configure_target(local FEATURES a)",
            "bamboo_configure_target(sibling)",
            selection.effective("local", ("a",)),
            selection.effective("sibling", ()),
        ]),
    )
    selection.reject(
        "project-configure-after-target",
        "\n".join([
            selection.feature("b"),
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker)",
            "bamboo_configure_project(FEATURES b)",
        ]),
        ["cannot call bamboo_configure_project() after registering target(s) 'worker'", "move it before target registration"],
    )
    selection.configure(
        "configured-project-default",
        "\n".join([
            selection.feature("b"),
            "bamboo_configure_project(FEATURES b)",
            "add_library(first INTERFACE)",
            "add_library(second INTERFACE)",
            "bamboo_configure_target(first)",
            "bamboo_configure_target(second)",
            selection.effective("first", ("b",)),
            selection.effective("second", ("b",)),
        ]),
    )


if __name__ == "__main__":
    main()
