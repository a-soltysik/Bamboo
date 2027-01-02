import targets_support as targets


def main():
    targets.reject(
        "utility-target",
        "add_custom_target(worker)\nbamboo_configure_target(worker)",
        ["Project 'TargetRegistrationFixture'", "target 'worker'", "unsupported type", "UTILITY", "supported types"],
    )
    targets.reject(
        "unknown-imported-library",
        "add_library(vendor UNKNOWN IMPORTED)\nbamboo_configure_target(vendor)",
        ["cannot configure imported", "vendor", "locally defined target"],
    )


if __name__ == "__main__":
    main()
