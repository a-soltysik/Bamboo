import callback_support as callbacks


def callback(feature, phase, scope):
    argument = "${ARGC}:${ARGV}" if scope in ("PROJECT", "TOP_LEVEL") else "${ARGC}:${ARGV0}"
    return "\n".join([
        f"function(_{phase}_{feature}{' target' if scope in ('BOTH', 'TARGET') else ''})",
        f'    file(APPEND "${{CMAKE_BINARY_DIR}}/events.log" "{phase}:{feature}:{argument}\\n")',
        "endfunction()",
    ])


def declaration(feature, scope):
    types = ["${_BAMBOO_ALL_TARGETS}"] if scope in ("BOTH", "TARGET") else None
    return callbacks.declaration(feature, scope, types, apply=f"_apply_{feature}", validate=f"_validate_{feature}")


def main():
    feature_specs = (("project", "PROJECT"), ("top", "TOP_LEVEL"), ("both", "BOTH"), ("target", "TARGET"))
    parts = []
    for feature, scope in feature_specs:
        parts.extend([callback(feature, "validate", scope), callback(feature, "apply", scope), declaration(feature, scope)])
    parts.extend([
        "bamboo_configure_project(FEATURES both top project)",
        "add_library(inherited INTERFACE)",
        "add_library(excluded INTERFACE)",
        "bamboo_configure_target(inherited)",
        "bamboo_configure_target(excluded FEATURES target EXCLUDE_FEATURES both)",
    ])
    callbacks.configure(
        "scope-arguments-and-phase-order",
        "\n".join(parts),
        [
            "validate:project:0:", "validate:top:0:", "apply:project:0:", "apply:top:0:",
            "validate:both:1:inherited", "apply:both:1:inherited",
            "validate:target:1:excluded", "apply:target:1:excluded",
        ],
    )


if __name__ == "__main__":
    main()
