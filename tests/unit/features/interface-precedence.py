import selection_support as selection


def declarations():
    return "\n".join([
        selection.feature("a", types=["${_BAMBOO_ALL_TARGETS}"]),
        selection.feature("b", types=["${_BAMBOO_COMPILED_TARGETS}"]),
    ])


def main():
    selection.reject(
        "explicit-addition-is-incompatible",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a b)",
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(interface FEATURES b)",
        ]),
        ["target 'interface' has type 'INTERFACE_LIBRARY'", "incompatible with explicitly selected feature 'b'"],
    )
    selection.configure(
        "inherited-incompatible-feature-filtered",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a b)",
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(interface)",
            selection.effective("interface", ("a",)),
        ]),
    )
    selection.configure(
        "explicit-addition-excluded",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a b)",
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(interface FEATURES b EXCLUDE_FEATURES b)",
            selection.effective("interface", ("a",)),
        ]),
    )


if __name__ == "__main__":
    main()
