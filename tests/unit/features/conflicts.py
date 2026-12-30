import selection_support as selection


def declarations():
    return "\n".join([
        selection.feature("a", conflicts=("b",)),
        selection.feature("b", conflicts=("a",)),
        selection.validate_registry(),
    ])


def main():
    selection.reject(
        "same-target",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a)",
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker FEATURES b)",
        ]),
        ["target 'worker'", "conflicting features 'a' and 'b'"],
    )
    selection.configure(
        "separate-targets",
        "\n".join([
            declarations(),
            "add_library(first INTERFACE)",
            "add_library(second INTERFACE)",
            "bamboo_configure_target(first FEATURES a)",
            "bamboo_configure_target(second FEATURES b)",
            selection.effective("first", ("a",)),
            selection.effective("second", ("b",)),
        ]),
    )
    selection.configure(
        "exclude-inherited-conflict",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a)",
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker FEATURES b EXCLUDE_FEATURES a)",
            selection.effective("worker", ("b",)),
        ]),
    )


if __name__ == "__main__":
    main()
