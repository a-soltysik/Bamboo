import registration_support as features


def main():
    features.reject(
        "self-conflict",
        features.declaration("a", "PROJECT", conflicts=("a",)) + "\n_bamboo_validate_feature_registry()",
        ["Feature 'a'", "declares itself in CONFLICTS", "remove 'a'"],
    )
    features.configure(
        "no-conflict",
        features.declaration("a", "PROJECT") + "\n_bamboo_validate_feature_registry()",
    )


if __name__ == "__main__":
    main()
