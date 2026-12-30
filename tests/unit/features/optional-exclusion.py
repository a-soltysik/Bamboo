import selection_support as selection


def project_body(inherit_b):
    defaults = "a b" if inherit_b else "a"
    sibling = "a;b" if inherit_b else "a"
    return "\n".join([
        selection.feature("a"),
        selection.feature("b"),
        selection.validate_registry(),
        f"bamboo_configure_project(FEATURES {defaults})",
        "add_library(excluded INTERFACE)",
        "add_library(sibling INTERFACE)",
        "bamboo_configure_target(excluded EXCLUDE_FEATURES b)",
        "bamboo_configure_target(sibling)",
        selection.effective("excluded", ("a",)),
        selection.effective("sibling", tuple(sibling.split(";"))),
    ])


def main():
    selection.configure("exclude-inherited-absent", project_body(False))
    selection.configure("exclude-inherited-present", project_body(True))


if __name__ == "__main__":
    main()
