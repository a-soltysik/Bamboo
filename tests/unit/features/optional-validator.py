import callback_support as callbacks


def main():
    apply = "\n".join([
        "function(_apply_static target)",
        '    file(APPEND "${CMAKE_BINARY_DIR}/events.log" "apply:static:${target}\\n")',
        "endfunction()",
    ])
    declaration = callbacks.declaration("static-only", types=["STATIC_LIBRARY"], apply="_apply_static")
    body = apply + "\n" + declaration + "\nfile(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")\nadd_library(static STATIC unit.cpp)\nbamboo_configure_target(static FEATURES static-only)"
    callbacks.configure("without-validator", body, ["apply:static:static"], languages="CXX")
    callbacks.reject(
        "incompatible-explicit-selection",
        apply + "\n" + declaration + "\nfile(WRITE \"${CMAKE_CURRENT_SOURCE_DIR}/unit.cpp\" \"int main() { return 0; }\\n\")\nadd_executable(executable unit.cpp)\nbamboo_configure_target(executable FEATURES static-only)",
        ["target 'executable' has type 'EXECUTABLE'", "incompatible with explicitly selected feature 'static-only'"],
        [],
        languages="CXX",
    )
    callbacks.reject(
        "missing-apply",
        callbacks.declaration("missing-apply", apply=None),
        ["Feature 'missing-apply' requires APPLY"],
    )
    callbacks.reject(
        "undefined-validator",
        callbacks.declaration("undefined-validator", apply="_bamboo_test_apply", validate="_missing_validator"),
        ["Feature 'undefined-validator' names undefined VALIDATE command '_missing_validator'"],
    )


if __name__ == "__main__":
    main()
