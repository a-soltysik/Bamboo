import bamboo_test
import targets_support as targets


def main():
    source, build = targets.configure("project-once", "bamboo_configure_project()")
    bamboo_test.configure(source, build, compiler=False)
    targets.reject(
        "project-repeat-identical",
        "bamboo_configure_project()\nbamboo_configure_project()",
        ["Project 'TargetRegistrationFixture'", "already called bamboo_configure_project()", "first call", "repeated call", "Combine feature lists"],
    )
    targets.reject(
        "project-repeat-changed",
        "bamboo_configure_project()\nbamboo_configure_project(FEATURES demo-check)",
        ["already called bamboo_configure_project()", "Combine feature lists"],
    )
    targets.reject(
        "project-after-target",
        "add_library(worker INTERFACE)\nbamboo_configure_target(worker)\nbamboo_configure_project()",
        ["cannot call bamboo_configure_project()", "after registering", "worker", "before target registration"],
    )
    targets.reject(
        "project-repeat-from-subdirectory",
        "bamboo_configure_project()\nadd_subdirectory(child)",
        ["already called bamboo_configure_project()", "first call", "repeated call"],
        children={"child/CMakeLists.txt": "bamboo_configure_project()\n"},
    )


if __name__ == "__main__":
    main()
