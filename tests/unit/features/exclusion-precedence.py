import selection_support as selection


def project_body(inherit_b, reverse):
    defaults = "a b" if inherit_b else "a"
    first = "bamboo_configure_target(first FEATURES a b EXCLUDE_FEATURES b)"
    second = "bamboo_configure_target(second EXCLUDE_FEATURES b FEATURES a b)"
    if reverse:
        first, second = second, first
    return "\n".join([
        selection.feature("a"),
        selection.feature("b"),
        selection.validate_registry(),
        f"bamboo_configure_project(FEATURES {defaults})",
        "add_library(first INTERFACE)",
        "add_library(second INTERFACE)",
        first,
        second,
        selection.effective("first", ("a",)),
        selection.effective("second", ("a",)),
    ])


def main():
    for inherited in (False, True):
        for reverse in (False, True):
            selection.configure(f"inherit-{inherited}-reverse-{reverse}", project_body(inherited, reverse))
    selection.reject(
        "unknown-in-both-lists",
        "\n".join([
            selection.feature("a"),
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker FEATURES a missing EXCLUDE_FEATURES missing)",
        ]),
        ["target 'worker'", "unknown feature", "'missing'", "registered features: a"],
    )


if __name__ == "__main__":
    main()
