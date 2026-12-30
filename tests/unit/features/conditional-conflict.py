import callback_support as callbacks


def fixture(mode, exclude_a=False):
    parts = [
        "function(_validate_a target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "validate:a\\n")',
        "endfunction()",
        "function(_apply_a target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:a\\n")',
        "endfunction()",
        "function(_validate_b target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "validate:b\\n")',
        '    _bamboo_has_feature("${target}" a _has_a)',
        '    if(_mode STREQUAL "reject" AND _has_a)',
        '        message(FATAL_ERROR "Target ${target} conditionally conflicts features a and b in fixture mode ${_mode}.")',
        "    endif()",
        "endfunction()",
        "function(_apply_b target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:b\\n")',
        "endfunction()",
        callbacks.declaration("a", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_a", validate="_validate_a"),
        callbacks.declaration("b", types=["${_BAMBOO_ALL_TARGETS}"], apply="_apply_b", validate="_validate_b"),
        f"set(_mode {mode})",
        "add_library(worker INTERFACE)",
    ]
    exclusion = " EXCLUDE_FEATURES a" if exclude_a else ""
    parts.append(f"bamboo_configure_target(worker FEATURES a b{exclusion})")
    return "\n".join(parts)


def main():
    callbacks.configure("allowed-mode", fixture("allow"), ["validate:a", "validate:b", "apply:a", "apply:b"])
    callbacks.reject(
        "rejected-mode",
        fixture("reject"),
        ["Target worker conditionally conflicts features a and b in fixture mode reject"],
        ["validate:a", "validate:b"],
    )
    callbacks.configure("excluded-in-rejected-mode", fixture("reject", True), ["validate:b", "apply:b"])


if __name__ == "__main__":
    main()
