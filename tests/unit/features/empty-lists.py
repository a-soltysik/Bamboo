import selection_support as selection


def main():
    feature = selection.feature("a")
    selection.configure(
        "unconfigured-project",
        "\n".join([
            feature,
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker)",
            selection.effective("worker", ()),
        ]),
    )
    selection.configure(
        "empty-project-arguments",
        "\n".join([
            feature,
            "bamboo_configure_project()",
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker)",
            selection.effective("worker", ()),
        ]),
    )
    selection.configure(
        "empty-project-feature-list",
        "\n".join([
            feature,
            "bamboo_configure_project(FEATURES)",
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker)",
            selection.effective("worker", ()),
        ]),
    )
    targets = ("no-lists", "empty-features", "empty-exclusions", "both-empty", "empty-expansion")
    selection.configure(
        "empty-target-arguments",
        "\n".join([
            feature,
            "bamboo_configure_project(FEATURES a)",
            "set(_empty)",
            *[f"add_library({target} INTERFACE)" for target in targets],
            "bamboo_configure_target(no-lists)",
            "bamboo_configure_target(empty-features FEATURES)",
            "bamboo_configure_target(empty-exclusions EXCLUDE_FEATURES)",
            "bamboo_configure_target(both-empty FEATURES EXCLUDE_FEATURES)",
            "bamboo_configure_target(empty-expansion FEATURES ${_empty} EXCLUDE_FEATURES ${_empty})",
            *[selection.effective(target, ("a",)) for target in targets],
        ]),
    )
    for label, call in (("no-arguments", "bamboo_configure_project()"), ("empty-feature-list", "bamboo_configure_project(FEATURES)")):
        selection.reject(
            f"duplicate-project-{label}",
            f"{feature}\n{call}\n{call}",
            ["already called bamboo_configure_project()", "Combine feature lists in one call"],
        )
    for label, call in (("no-arguments", "bamboo_configure_target(worker)"), ("empty-feature-list", "bamboo_configure_target(worker FEATURES)")):
        selection.reject(
            f"duplicate-target-{label}",
            "\n".join([feature, "add_library(worker INTERFACE)", call, call]),
            ["target 'worker' is already registered", "Combine feature lists in one call"],
        )
    selection.reject(
        "missing-target-name",
        feature + "\nbamboo_configure_target()",
        ["Function invoked with incorrect arguments", "bamboo_configure_target"],
    )


if __name__ == "__main__":
    main()
