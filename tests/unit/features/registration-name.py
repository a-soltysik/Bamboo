import registration_support as features


def main():
    body = "\n".join([
        features.declaration("a", "PROJECT"),
        features.declaration("check-cxx20", "PROJECT"),
        features.declaration("check-2", "PROJECT"),
        'get_property(_names GLOBAL PROPERTY _BAMBOO_GLOBAL_REGISTERED_FEATURES)',
        'if(NOT _names STREQUAL "a;check-cxx20;check-2")',
        '    message(FATAL_ERROR "Feature registry changed valid names: ${_names}.")',
        "endif()",
    ])
    features.configure("valid-names", body)

    for index, name in enumerate(("", "Warnings", "warnings_as_errors", "cuda--memcheck", "-format", "format-", "2check", "café")):
        expected = ["empty NAME"] if not name else ["Feature name"]
        features.reject(f"invalid-name-{index}", features.declaration(name, "PROJECT"), expected)


if __name__ == "__main__":
    main()
