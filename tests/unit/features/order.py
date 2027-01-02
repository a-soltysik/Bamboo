import targets_support as targets


def main():
    targets.reject(
        "missing-target",
        "bamboo_configure_target(worker)",
        ["Project 'TargetRegistrationFixture'", "cannot configure missing target", "worker", "create the target first"],
    )
    targets.configure(
        "target-order-a-b",
        "add_library(a INTERFACE)\nadd_library(b INTERFACE)\nbamboo_configure_target(a)\nbamboo_configure_target(b)",
    )
    targets.configure(
        "target-order-b-a",
        "add_library(a INTERFACE)\nadd_library(b INTERFACE)\nbamboo_configure_target(b)\nbamboo_configure_target(a)",
    )


if __name__ == "__main__":
    main()
