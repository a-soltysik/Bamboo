import registration_support as features


def main():
    features.reject(
        "unknown-conflict",
        features.declaration("a", "PROJECT", conflicts=("b",)) + "\n_bamboo_validate_feature_registry()",
        ["Feature 'a'", "unknown conflict 'b'", "register 'b'", "remove it"],
    )
    body = "\n".join([
        features.declaration("a", "PROJECT", conflicts=("b",)),
        features.declaration("b", "PROJECT", conflicts=("a",)),
        "_bamboo_validate_feature_registry()",
    ])
    features.configure("forward-conflict", body)


if __name__ == "__main__":
    main()
