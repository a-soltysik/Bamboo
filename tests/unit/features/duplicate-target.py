import bamboo_test
import targets_support as targets


def main():
    source, build = targets.configure(
        "target-once",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker)",
    )
    bamboo_test.configure(source, build, compiler=False)
    targets.reject(
        "target-repeat-identical",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker)\nbamboo_configure_target(worker)",
        ["Project 'TargetRegistrationFixture'", "target 'worker' is already registered", "first call", "repeated call", "Combine feature lists"],
    )
    targets.reject(
        "target-repeat-changed",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker FOLDER src)\nbamboo_configure_target(worker FOLDER public)",
        ["target 'worker' is already registered", "Combine feature lists"],
    )


if __name__ == "__main__":
    main()
