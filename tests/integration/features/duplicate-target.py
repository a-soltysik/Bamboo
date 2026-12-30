import package_support as package


def main():
    package.reject(
        "duplicate-target",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker FOLDER src)\nbamboo_configure_target(worker FOLDER public)",
        ["Project 'FeatureConsumer'", "target 'worker' is already registered", "first", "repeated", "Combine feature lists"],
    )


if __name__ == "__main__":
    main()
