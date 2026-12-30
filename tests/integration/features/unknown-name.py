import package_support as package


def main():
    package.reject(
        "unknown-name",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker FEATURES demo-check)",
        ["Project 'FeatureConsumer'", "target 'worker'", "unknown feature", "'demo-check'", "registered features: none registered"],
    )


if __name__ == "__main__":
    main()
