import selection_support as selection


def main():
    body = "\n".join([
        selection.feature("t", "TARGET"),
        selection.validate_registry(),
        "add_library(both INTERFACE)",
        "add_library(excluded INTERFACE)",
        "add_library(selected INTERFACE)",
        "bamboo_configure_target(both FEATURES t EXCLUDE_FEATURES t)",
        "bamboo_configure_target(excluded EXCLUDE_FEATURES t)",
        "bamboo_configure_target(selected FEATURES t)",
        selection.effective("both", ()),
        selection.effective("excluded", ()),
        selection.effective("selected", ("t",)),
    ])
    selection.configure("target-only-exclusion", body)


if __name__ == "__main__":
    main()
