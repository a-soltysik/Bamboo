import selection_support as selection


def main():
    body = "\n".join([
        selection.feature("a"),
        selection.feature("b"),
        selection.feature("c", "TARGET"),
        selection.validate_registry(),
        "bamboo_configure_project(FEATURES b a a)",
        "add_library(inherited INTERFACE)",
        "add_library(local INTERFACE)",
        "add_library(unregistered INTERFACE)",
        "bamboo_configure_target(inherited)",
        "bamboo_configure_target(local FEATURES c a c EXCLUDE_FEATURES b)",
        selection.effective("inherited", ("a", "b")),
        selection.effective("local", ("a", "c")),
        "_bamboo_is_target_registered(unregistered _registered)",
        "if(_registered)\nmessage(FATAL_ERROR \"Unregistered target received state.\")\nendif()",
    ])
    selection.configure("inheritance", body)


if __name__ == "__main__":
    main()
