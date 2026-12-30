import registration_support as features


def main():
    for scope in ("PROJECT", "TOP_LEVEL"):
        features.configure(f"without-types-{scope.lower()}", features.declaration("a", scope))
        for label, types in (("empty", []), ("static", ["STATIC_LIBRARY"])):
            features.reject(
                f"forbidden-{scope.lower()}-{label}",
                features.declaration("a", scope, types),
                ["Feature 'a'", f"SCOPE '{scope}'", "must not specify TARGET_TYPES", "remove", "keyword"],
            )


if __name__ == "__main__":
    main()
