import targets_support as targets


def main():
    feature = targets.declaration("a", "BOTH", ["INTERFACE_LIBRARY"])
    for selection in ("", " FEATURES a"):
        targets.reject(
            "imported-" + ("selected" if selection else "empty"),
            feature + f"\nadd_library(vendor INTERFACE IMPORTED)\nbamboo_configure_target(vendor{selection})",
            ["Project 'TargetRegistrationFixture'", "cannot configure imported", "vendor", "locally defined target"],
        )
    targets.configure("local-empty", "add_library(vendor INTERFACE)\nbamboo_configure_target(vendor)")
    targets.configure("local-selected", feature + "\nadd_library(vendor INTERFACE)\nbamboo_configure_target(vendor FEATURES a)", expect_apply=True)


if __name__ == "__main__":
    main()
