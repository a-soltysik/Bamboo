import callback_support as callbacks


def fixture(fail, exclude=False):
    parts = []
    for feature in ("a", "b", "c"):
        parts.extend([
            f"function(_validate_{feature} target)",
            f'    file(APPEND "${{CMAKE_BINARY_DIR}}/events.log" "validate:{feature}\\n")',
            '    if(_fail_validation AND "${target}" STREQUAL "worker" AND "' + feature + '" STREQUAL "c")',
            '        message(FATAL_ERROR "Fixture missing tool for feature c on target ${target}.")',
            "    endif()",
            "endfunction()",
            f"function(_apply_{feature} target)",
            f'    file(APPEND "${{CMAKE_BINARY_DIR}}/events.log" "apply:{feature}\\n")',
            "endfunction()",
            callbacks.declaration(feature, types=["${_BAMBOO_ALL_TARGETS}"], apply=f"_apply_{feature}", validate=f"_validate_{feature}"),
        ])
    parts.extend(["set(_fail_validation " + ("TRUE" if fail else "FALSE") + ")", "add_library(worker INTERFACE)"])
    exclusion = " EXCLUDE_FEATURES c" if exclude else ""
    parts.append(f"bamboo_configure_target(worker FEATURES c a b{exclusion})")
    return "\n".join(parts)


def main():
    callbacks.configure(
        "all-validation-before-application",
        fixture(False),
        ["validate:a", "validate:b", "validate:c", "apply:a", "apply:b", "apply:c"],
    )
    callbacks.reject(
        "last-validation-fails",
        fixture(True),
        ["Fixture missing tool for feature c on target worker"],
        ["validate:a", "validate:b", "validate:c"],
    )
    callbacks.configure(
        "excluded-missing-tool-is-not-probed",
        fixture(True, True),
        ["validate:a", "validate:b", "apply:a", "apply:b"],
    )


if __name__ == "__main__":
    main()
