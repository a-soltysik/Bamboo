import selection_support as selection


def declarations():
    return "\n".join([
        selection.feature("all-group", types=["${_BAMBOO_ALL_TARGETS}"]),
        selection.feature("all-explicit", types=[
            "EXECUTABLE", "STATIC_LIBRARY", "SHARED_LIBRARY", "MODULE_LIBRARY", "OBJECT_LIBRARY", "INTERFACE_LIBRARY"
        ]),
        selection.feature("compiled-group", types=["${_BAMBOO_COMPILED_TARGETS}"]),
        selection.feature("compiled-explicit", types=[
            "EXECUTABLE", "STATIC_LIBRARY", "SHARED_LIBRARY", "MODULE_LIBRARY", "OBJECT_LIBRARY"
        ]),
    ])


def main():
    compiled = ("executable", "static", "shared", "module", "object")
    selection.configure(
        "approved-type-groups",
        "\n".join([
            declarations(),
            "file(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")",
            "add_executable(executable unit.cpp)",
            "add_library(static STATIC unit.cpp)",
            "add_library(shared SHARED unit.cpp)",
            "add_library(module MODULE unit.cpp)",
            "add_library(object OBJECT unit.cpp)",
            "add_library(interface INTERFACE)",
            *[
                f"bamboo_configure_target({target} FEATURES all-group all-explicit compiled-group compiled-explicit)"
                for target in compiled
            ],
            "bamboo_configure_target(interface FEATURES all-group all-explicit)",
            *[
                selection.effective(target, ("all-group", "all-explicit", "compiled-group", "compiled-explicit"))
                for target in compiled
            ],
            selection.effective("interface", ("all-group", "all-explicit")),
        ]),
        languages="CXX",
    )
    selection.reject(
        "compiled-group-on-interface",
        "\n".join([declarations(), "add_library(interface INTERFACE)", "bamboo_configure_target(interface FEATURES compiled-group)"]),
        ["target 'interface' has type 'INTERFACE_LIBRARY'", "incompatible with explicitly selected feature 'compiled-group'"],
    )


if __name__ == "__main__":
    main()
