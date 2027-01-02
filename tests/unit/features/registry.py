import registration_support as features


def main():
    body = "\n".join([
        features.declaration("a", "BOTH", ["STATIC_LIBRARY"], ["later", "later"]),
        features.declaration("b", "PROJECT", validate="_bamboo_test_validate"),
        features.declaration("c", "TARGET", ["INTERFACE_LIBRARY"]),
        features.declaration("d", "TOP_LEVEL"),
        features.declaration("overlap", "TARGET", ["${_BAMBOO_COMPILED_TARGETS}", "STATIC_LIBRARY", "STATIC_LIBRARY"]),
        'get_property(_names GLOBAL PROPERTY _BAMBOO_GLOBAL_REGISTERED_FEATURES)',
        'if(NOT _names STREQUAL "a;b;c;d;overlap")',
        '    message(FATAL_ERROR "Feature registration order changed: ${_names}.")',
        "endif()",
        'get_property(_scope GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_A_SCOPE)',
        'get_property(_types GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_A_TARGET_TYPES)',
        'get_property(_conflicts GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_A_CONFLICTS)',
        'get_property(_apply GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_A_APPLY)',
        'get_property(_validate GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_A_VALIDATE)',
        'if(NOT _scope STREQUAL "BOTH" OR NOT _types STREQUAL "STATIC_LIBRARY" OR NOT _conflicts STREQUAL "later;later" OR NOT _apply STREQUAL "_bamboo_test_apply" OR _validate)',
        '    message(FATAL_ERROR "Feature a metadata was not stored exactly.")',
        "endif()",
        'get_property(_types GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_OVERLAP_TARGET_TYPES)',
        'if(NOT _types STREQUAL "EXECUTABLE;STATIC_LIBRARY;SHARED_LIBRARY;MODULE_LIBRARY;OBJECT_LIBRARY")',
        '    message(FATAL_ERROR "Overlapping target types were not deduplicated: ${_types}.")',
        "endif()",
        'get_property(_validate GLOBAL PROPERTY _BAMBOO_GLOBAL_FEATURE_B_VALIDATE)',
        'if(NOT _validate STREQUAL "_bamboo_test_validate")',
        '    message(FATAL_ERROR "VALIDATE metadata was not stored.")',
        "endif()",
    ])
    features.configure("valid-registry", body)

    feature = features.declaration("a", "PROJECT")
    features.reject("duplicate", feature + "\n" + feature, ["already registered", "a"])
    features.reject(
        "missing-scope",
        "_bamboo_register_feature(NAME a APPLY _bamboo_test_apply)",
        ["Feature 'a'", "requires exactly one SCOPE"],
    )
    features.reject("unknown-scope", features.declaration("a", "INVALID"), ["Feature 'a'", "unknown SCOPE", "INVALID"])
    features.reject(
        "multiple-scope-values",
        "_bamboo_register_feature(NAME a SCOPE BOTH PROJECT TARGET_TYPES STATIC_LIBRARY APPLY _bamboo_test_apply)",
        ["Feature 'a'", "unexpected argument", "exactly one value"],
    )
    features.reject("missing-apply", "_bamboo_register_feature(NAME a SCOPE PROJECT)", ["Feature 'a'", "requires APPLY"])
    features.reject("unknown-apply", features.declaration("a", "PROJECT", apply="_bamboo_missing_apply"), ["Feature 'a'", "undefined APPLY", "_bamboo_missing_apply"])
    features.reject("unknown-validator", features.declaration("a", "PROJECT", validate="_bamboo_missing_validate"), ["Feature 'a'", "undefined VALIDATE", "_bamboo_missing_validate"])


if __name__ == "__main__":
    main()
