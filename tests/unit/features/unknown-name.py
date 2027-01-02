import selection_support as selection


def main():
    feature = selection.feature("valid-check")
    selection.reject(
        "project-typo",
        "\n".join([feature, "bamboo_configure_project(FEATURES valid-check warnigns)"]),
        ["Project 'TargetRegistrationFixture'", "unknown feature 'warnigns'", "valid-check"],
    )
    selection.reject(
        "target-typo",
        "\n".join([feature, "add_library(worker INTERFACE)", "bamboo_configure_target(worker FEATURES valid-check warnigns)"]),
        ["target 'worker'", "unknown feature 'warnigns'", "valid-check"],
    )
    selection.reject(
        "exclude-typo",
        "\n".join([feature, "add_library(worker INTERFACE)", "bamboo_configure_target(worker EXCLUDE_FEATURES warnigns)"]),
        ["target 'worker'", "unknown feature 'warnigns'", "valid-check"],
    )


if __name__ == "__main__":
    main()
