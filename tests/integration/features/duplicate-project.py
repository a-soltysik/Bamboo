import package_support as package


def main():
    package.reject(
        "duplicate-project",
        "bamboo_configure_project()\nbamboo_configure_project(FEATURES)",
        ["Project 'FeatureConsumer'", "already called bamboo_configure_project()", "first call", "repeated call", "Combine feature lists"],
    )


if __name__ == "__main__":
    main()
