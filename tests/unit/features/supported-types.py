import selection_support as selection


def main():
    targets = ("executable", "static", "shared", "module", "object", "interface")
    selection.configure(
        "all-supported-target-types",
        "\n".join([
            selection.feature("all-types", types=["${_BAMBOO_ALL_TARGETS}"]),
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_executable(executable unit.cpp)",
            "add_library(static STATIC unit.cpp)",
            "add_library(shared SHARED unit.cpp)",
            "add_library(module MODULE unit.cpp)",
            "add_library(object OBJECT unit.cpp)",
            "add_library(interface INTERFACE)",
            *[f"bamboo_configure_target({target} FEATURES all-types)" for target in targets],
            *[selection.effective(target, ("all-types",)) for target in targets],
        ]),
        languages="CXX",
    )
    for type_name in ("UTILITY", "UNKNOWN_LIBRARY"):
        selection.reject(
            f"unsupported-{type_name.lower().replace('_', '-')}",
            selection.feature("all-types", types=["STATIC_LIBRARY", type_name]),
            [f"unsupported TARGET_TYPES value '{type_name}'"],
        )


if __name__ == "__main__":
    main()
