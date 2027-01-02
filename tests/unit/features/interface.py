import selection_support as selection


def declarations():
    return "\n".join([
        selection.feature("a", types=["${_BAMBOO_ALL_TARGETS}"]),
        selection.feature("b", types=["${_BAMBOO_COMPILED_TARGETS}"]),
    ])


def main():
    selection.configure(
        "interface-and-compiled-sibling",
        "\n".join([
            declarations(),
            "bamboo_configure_project(FEATURES a b)",
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_library(interface INTERFACE)",
            "add_library(static STATIC unit.cpp)",
            "bamboo_configure_target(interface)",
            "bamboo_configure_target(static)",
            selection.effective("interface", ("a",)),
            selection.effective("static", ("a", "b")),
        ]),
        languages="CXX",
    )
    selection.reject(
        "explicit-incompatible-interface",
        "\n".join([
            declarations(),
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(interface FEATURES a b)",
        ]),
        ["target 'interface' has type 'INTERFACE_LIBRARY'", "incompatible with explicitly selected feature 'b'"],
    )
    selection.configure(
        "exclude-incompatible-interface",
        "\n".join([
            declarations(),
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(interface FEATURES a b EXCLUDE_FEATURES b)",
            selection.effective("interface", ("a",)),
        ]),
    )


if __name__ == "__main__":
    main()
