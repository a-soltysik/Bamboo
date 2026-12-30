import selection_support as selection


def main():
    selection.configure(
        "duplicate-and-overlapping-types",
        "\n".join([
            selection.feature("compiled", types=["${_BAMBOO_COMPILED_TARGETS}", "STATIC_LIBRARY", "STATIC_LIBRARY"]),
            selection.feature("combined", types=["${_BAMBOO_COMPILED_TARGETS}", "${_BAMBOO_ALL_TARGETS}", "STATIC_LIBRARY", "STATIC_LIBRARY"]),
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_library(static STATIC unit.cpp)",
            "add_library(interface INTERFACE)",
            "bamboo_configure_target(static FEATURES compiled)",
            "bamboo_configure_target(interface FEATURES combined)",
            selection.effective("static", ("compiled",)),
            selection.effective("interface", ("combined",)),
        ]),
        languages="CXX",
    )
    selection.reject(
        "unknown-overlapping-type",
        selection.feature("combined", types=["${_BAMBOO_COMPILED_TARGETS}", "${_BAMBOO_ALL_TARGETS}", "UNKNOWN_LIBRARY"]),
        ["unsupported TARGET_TYPES value 'UNKNOWN_LIBRARY'"],
    )


if __name__ == "__main__":
    main()
