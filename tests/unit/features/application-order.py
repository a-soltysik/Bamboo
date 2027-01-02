import callback_support as callbacks


def fixture(selection, defaults=None, exclusions=None):
    parts = []
    for feature in ("b", "a", "c"):
        parts.extend([
            f"function(_apply_{feature} target)",
            f'    file(APPEND "${{CMAKE_BINARY_DIR}}/events.log" "apply:{feature}\\n")',
            "endfunction()",
            callbacks.declaration(feature, types=["${_BAMBOO_ALL_TARGETS}"], apply=f"_apply_{feature}"),
        ])
    if defaults:
        parts.append(f"bamboo_configure_project(FEATURES {defaults})")
    parts.extend(["add_library(worker INTERFACE)", f"bamboo_configure_target(worker FEATURES {selection}" + (f" EXCLUDE_FEATURES {exclusions}" if exclusions else "") + ")"])
    return "\n".join(parts)


def main():
    expected = ["apply:b", "apply:a", "apply:c"]
    callbacks.configure("local-a-b-c", fixture("a b c"), expected)
    callbacks.configure("local-c-b-a", fixture("c b a"), expected)
    callbacks.configure("inherited-c-a-and-local-b", fixture("b", "c a"), expected)
    callbacks.configure("excluded-inherited-a", fixture("b", "c a", "a"), ["apply:b", "apply:c"])


if __name__ == "__main__":
    main()
