import callback_support as callbacks


def fixture(reverse):
    parts = [
        "function(_validate_a target)",
        '    _bamboo_has_feature("${target}" b _enabled)',
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "validate:a:${target}:b=${_enabled}\\n")',
        "endfunction()",
        "function(_apply_a target)",
        '    _bamboo_has_feature("${target}" b _enabled)',
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:a:${target}:b=${_enabled}\\n")',
        "endfunction()",
        "function(_apply_b target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:b:${target}\\n")',
        "endfunction()",
        callbacks.declaration("a", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_a", validate="_validate_a"),
        callbacks.declaration("b", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_b"),
        "bamboo_configure_project(FEATURES a b)",
        "add_library(inherited INTERFACE)",
        "add_library(excluded INTERFACE)",
    ]
    target_calls = [
        "bamboo_configure_target(inherited)",
        "bamboo_configure_target(excluded EXCLUDE_FEATURES b)",
    ]
    parts.extend(reversed(target_calls) if reverse else target_calls)
    return "\n".join(parts)


def events(inherited, excluded, reverse):
    target_events = lambda target, has_b: [f"validate:a:{target}:b={has_b}", f"apply:a:{target}:b={has_b}"]
    target_events_inherited = target_events(inherited, "TRUE") + [f"apply:b:{inherited}"]
    target_events_excluded = target_events(excluded, "FALSE")
    return target_events_excluded + target_events_inherited if reverse else target_events_inherited + target_events_excluded


def main():
    callbacks.configure("inherited-first", fixture(False), events("inherited", "excluded", False))
    callbacks.configure("excluded-first", fixture(True), events("inherited", "excluded", True))


if __name__ == "__main__":
    main()
