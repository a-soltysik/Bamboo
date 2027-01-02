import selection_support as selection


def main():
    feature = selection.feature("demo-check")
    for index, name in enumerate(("DEMO-CHECK", "Demo-Check")):
        selection.reject(
            f"project-case-{index}",
            feature + f"\nbamboo_configure_project(FEATURES {name})",
            ["Project 'TargetRegistrationFixture'", f"unknown feature '{name}'", "case-sensitive", "'demo-check'"],
        )
        selection.reject(
            f"target-case-{index}",
            feature + f"\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker FEATURES {name})",
            ["target 'worker'", f"unknown feature '{name}'", "case-sensitive", "'demo-check'"],
        )
        selection.reject(
            f"exclude-case-{index}",
            feature + f"\nadd_library(worker INTERFACE)\nbamboo_configure_target(worker EXCLUDE_FEATURES {name})",
            ["target 'worker'", f"unknown feature '{name}'", "case-sensitive", "'demo-check'"],
        )
    selection.configure(
        "exact-case",
        "\n".join([
            feature,
            "bamboo_configure_project(FEATURES demo-check)",
            "add_library(worker INTERFACE)",
            "bamboo_configure_target(worker EXCLUDE_FEATURES demo-check)",
            selection.effective("worker", ()),
        ]),
    )


if __name__ == "__main__":
    main()
