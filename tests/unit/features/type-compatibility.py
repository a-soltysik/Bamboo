import selection_support as selection


def declaration():
    return selection.feature("b", types=["STATIC_LIBRARY"])


def main():
    selection.configure(
        "inherited-compatible-only",
        "\n".join([
            declaration(),
            "bamboo_configure_project(FEATURES b)",
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_library(static STATIC unit.cpp)",
            "add_executable(executable unit.cpp)",
            "bamboo_configure_target(static)",
            "bamboo_configure_target(executable)",
            selection.effective("static", ("b",)),
            selection.effective("executable", ()),
        ]),
        languages="CXX",
    )
    for label, defaults in (("without-inheritance", ""), ("with-inheritance", "bamboo_configure_project(FEATURES b)\n")):
        selection.reject(
            f"explicit-incompatible-{label}",
            "\n".join([
                declaration(),
                defaults + "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
                "add_executable(executable unit.cpp)",
                "bamboo_configure_target(executable FEATURES b)",
            ]),
            ["target 'executable' has type 'EXECUTABLE'", "incompatible with explicitly selected feature 'b'"],
            languages="CXX",
        )
    selection.configure(
        "explicit-but-excluded",
        "\n".join([
            declaration(),
            "bamboo_configure_project(FEATURES b)",
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_executable(executable unit.cpp)",
            "bamboo_configure_target(executable FEATURES b EXCLUDE_FEATURES b)",
            selection.effective("executable", ()),
        ]),
        languages="CXX",
    )


if __name__ == "__main__":
    main()
