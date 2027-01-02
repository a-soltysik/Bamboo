import package_support as package


def main():
    package.configure("project-no-arguments", '''
        get_property(_registered GLOBAL PROPERTY _BAMBOO_GLOBAL_REGISTERED_FEATURES)
        if(NOT "${_registered}" STREQUAL "warnings;warnings-as-errors")
            message(FATAL_ERROR "Unexpected Bamboo feature registry: ${_registered}.")
        endif()
        add_library(worker INTERFACE)
        add_library(plain INTERFACE)
        bamboo_configure_project()
        bamboo_configure_target(worker)
        set(_empty)
        bamboo_configure_target(plain FEATURES ${_empty} EXCLUDE_FEATURES ${_empty})
    ''')
    package.configure("project-empty-features", '''
        add_library(worker INTERFACE)
        bamboo_configure_project(FEATURES)
        bamboo_configure_target(worker FEATURES)
    ''')


if __name__ == "__main__":
    main()
