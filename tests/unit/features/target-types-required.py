import registration_support as features


def main():
    for scope in ("BOTH", "TARGET"):
        features.configure(f"valid-{scope.lower()}", features.declaration("a", scope, ["STATIC_LIBRARY"]))
        features.reject(
            f"missing-{scope.lower()}",
            features.declaration("a", scope),
            ["Feature 'a'", f"SCOPE '{scope}'", "requires at least one TARGET_TYPES"],
        )
        features.reject(
            f"empty-{scope.lower()}",
            "set(_empty)\n" + features.declaration("a", scope, ["${_empty}"]),
            ["Feature 'a'", f"SCOPE '{scope}'", "requires at least one TARGET_TYPES"],
        )
        features.reject(
            f"unsupported-{scope.lower()}",
            features.declaration("a", scope, ["STATIC_LIBRARY", "UTILITY"]),
            ["Feature 'a'", f"SCOPE '{scope}'", "unsupported TARGET_TYPES", "UTILITY"],
        )


if __name__ == "__main__":
    main()
