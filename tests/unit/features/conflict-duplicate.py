import registration_support as features


def main():
    malformed = "\n".join([
        features.declaration("a", "PROJECT", conflicts=("b", "c", "b")),
        features.declaration("b", "PROJECT", conflicts=("a",)),
        features.declaration("c", "PROJECT", conflicts=("a",)),
        "_bamboo_validate_feature_registry()",
    ])
    features.reject("duplicate-conflict", malformed, ["Feature 'a'", "repeats 'b'", "CONFLICTS"])

    valid = "\n".join([
        features.declaration("a", "PROJECT", conflicts=("b", "c")),
        features.declaration("b", "PROJECT", conflicts=("a",)),
        features.declaration("c", "PROJECT", conflicts=("a",)),
        "_bamboo_validate_feature_registry()",
    ])
    features.configure("unique-conflicts", valid)


if __name__ == "__main__":
    main()
