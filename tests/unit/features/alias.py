import targets_support as targets


def main():
    feature = targets.declaration("a", "BOTH", ["${_BAMBOO_ALL_TARGETS}"])
    targets.reject(
        "reject-alias",
        feature + "\nadd_library(drip_core INTERFACE)\nadd_library(Drip::Core ALIAS drip_core)\nbamboo_configure_target(Drip::Core FEATURES a)",
        ["Project 'TargetRegistrationFixture'", "alias 'Drip::Core'", "target 'drip_core'", "pass the underlying target name"],
    )
    targets.configure(
        "configure-underlying-target",
        feature + "\nadd_library(drip_core INTERFACE)\nadd_library(Drip::Core ALIAS drip_core)\nbamboo_configure_target(drip_core FEATURES a)",
        expect_apply=True,
    )


if __name__ == "__main__":
    main()
