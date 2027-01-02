import targets_support as targets


def main():
    targets.configure(
        "same-project-subdirectory",
        "add_subdirectory(child)\nbamboo_configure_target(child_worker)",
        {"child/CMakeLists.txt": "add_library(child_worker INTERFACE)\n"},
    )

    targets.reject(
        "parent-cannot-configure-child",
        "add_subdirectory(child)\nbamboo_configure_target(child_worker)",
        ["Project 'TargetRegistrationFixture'", "cannot configure target 'child_worker'", "owned by project at", "move the call into the target's owning project"],
        {"child/CMakeLists.txt": "project(Child LANGUAGES NONE)\nadd_library(child_worker INTERFACE)\n"},
    )

    targets.reject(
        "child-cannot-configure-parent",
        "add_library(parent_worker INTERFACE)\nadd_subdirectory(child)",
        ["Project 'Child'", "cannot configure target 'parent_worker'", "owned by project at", "move the call into the target's owning project"],
        {"child/CMakeLists.txt": "project(Child LANGUAGES NONE)\nbamboo_configure_target(parent_worker)\n"},
    )

    targets.reject(
        "same-named-sibling-projects",
        "add_subdirectory(child-a)\nadd_subdirectory(child-b)",
        ["Project 'SameName'", "cannot configure target 'a_worker'", "owned by project at", "move the call into the target's owning project"],
        {
            "child-a/CMakeLists.txt": "project(SameName LANGUAGES NONE)\nadd_library(a_worker INTERFACE)\nbamboo_configure_target(a_worker)\n",
            "child-b/CMakeLists.txt": "project(SameName LANGUAGES NONE)\nbamboo_configure_target(a_worker)\n",
        },
    )


if __name__ == "__main__":
    main()
