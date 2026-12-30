import registration_support as features


def declarations(order, reverse=True):
    a = features.declaration("a", "PROJECT", conflicts=("b",))
    b = features.declaration("b", "PROJECT", conflicts=("a",) if reverse else ())
    return "\n".join((a, b) if order == "a-first" else (b, a)) + "\n_bamboo_validate_feature_registry()"


def main():
    diagnostic = ["Feature 'a'", "CONFLICTS 'b'", "'b' does not declare 'a'", "add 'a'", "to 'b'", "CONFLICTS"]
    for order in ("a-first", "b-first"):
        features.configure(f"symmetric-{order}", declarations(order))
        features.reject(f"asymmetric-{order}", declarations(order, reverse=False), diagnostic)


if __name__ == "__main__":
    main()
