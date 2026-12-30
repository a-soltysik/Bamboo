from textwrap import dedent

import bamboo_test


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(content), encoding="utf-8")


def main():
    test = bamboo_test.context()
    source = test["work"] / "project-state" / "source"
    build = test["work"] / "project-state" / "build"
    write(source / "CMakeLists.txt", '''
        cmake_minimum_required(VERSION 3.31)
        project(Parent LANGUAGES NONE)
        include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Features.cmake")
        include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Targets.cmake")

        set(_parent_dir "${CMAKE_CURRENT_SOURCE_DIR}")
        _bamboo_set_project_defaults("${_parent_dir}" "")
        _bamboo_set_project_parameter("${_parent_dir}" sample-check NAMESPACE parent)
        add_subdirectory(child-a)
        add_subdirectory(child-b)
        add_subdirectory(unconfigured)

        _bamboo_get_project_defaults("${_parent_dir}" _defaults _defaults_set)
        _bamboo_get_project_parameter("${_parent_dir}" sample-check NAMESPACE _parameter _parameter_set)
        if(NOT _defaults_set OR NOT "${_defaults}" STREQUAL "" OR NOT _parameter_set OR NOT _parameter STREQUAL "parent")
            message(FATAL_ERROR "Parent project state was not preserved, including configured empty defaults.")
        endif()
        _bamboo_get_project_defaults("${_parent_dir}/child-a" _a_defaults _a_set)
        _bamboo_get_project_parameter("${_parent_dir}/child-a" sample-check NAMESPACE _a_parameter _a_parameter_set)
        _bamboo_get_project_defaults("${_parent_dir}/child-b" _b_defaults _b_set)
        _bamboo_get_project_parameter("${_parent_dir}/child-b" sample-check NAMESPACE _b_parameter _b_parameter_set)
        if(NOT _a_set OR NOT _b_set OR NOT _a_defaults STREQUAL "a-default" OR NOT _b_defaults STREQUAL "b-default")
            message(FATAL_ERROR "Same-named child projects shared project defaults.")
        endif()
        if(NOT _a_parameter_set OR NOT _b_parameter_set OR NOT _a_parameter STREQUAL "a-value" OR NOT _b_parameter STREQUAL "b-value")
            message(FATAL_ERROR "Same-named child projects shared configured parameters.")
        endif()
        if(DEFINED CACHE{_BAMBOO_PROJECT_DEFAULT_FEATURES} OR DEFINED CACHE{_BAMBOO_PROJECT_PARAMETER_SAMPLE_CHECK_NAMESPACE})
            message(FATAL_ERROR "Bamboo project state leaked into CMakeCache.txt.")
        endif()
    ''')
    write(source / "child-a" / "CMakeLists.txt", '''
        project(SameName LANGUAGES NONE)
        set(_owner_dir "${CMAKE_CURRENT_SOURCE_DIR}")
        _bamboo_set_project_defaults("${_owner_dir}" "a-default")
        _bamboo_set_project_parameter("${_owner_dir}" sample-check NAMESPACE a-value)
        add_subdirectory(reader)
    ''')
    write(source / "child-b" / "CMakeLists.txt", '''
        project(SameName LANGUAGES NONE)
        set(_owner_dir "${CMAKE_CURRENT_SOURCE_DIR}")
        _bamboo_set_project_defaults("${_owner_dir}" "b-default")
        _bamboo_set_project_parameter("${_owner_dir}" sample-check NAMESPACE b-value)
        add_subdirectory(reader)
    ''')
    write(source / "unconfigured" / "CMakeLists.txt", '''
        project(SameName LANGUAGES NONE)
        set(_owner_dir "${CMAKE_CURRENT_SOURCE_DIR}")
        add_subdirectory(reader)
    ''')
    write(source / "child-a" / "reader" / "CMakeLists.txt", '''
        _bamboo_get_project_defaults("${_owner_dir}" _defaults _defaults_set)
        _bamboo_get_project_parameter("${_owner_dir}" sample-check NAMESPACE _parameter _parameter_set)
        if(NOT _defaults_set OR NOT _parameter_set OR NOT _defaults STREQUAL "a-default" OR NOT _parameter STREQUAL "a-value")
            message(FATAL_ERROR "Child A state was not readable from its subdirectory.")
        endif()
    ''')
    write(source / "child-b" / "reader" / "CMakeLists.txt", '''
        _bamboo_get_project_defaults("${_owner_dir}" _defaults _defaults_set)
        _bamboo_get_project_parameter("${_owner_dir}" sample-check NAMESPACE _parameter _parameter_set)
        if(NOT _defaults_set OR NOT _parameter_set OR NOT _defaults STREQUAL "b-default" OR NOT _parameter STREQUAL "b-value")
            message(FATAL_ERROR "Child B state was not readable from its subdirectory.")
        endif()
    ''')
    write(source / "unconfigured" / "reader" / "CMakeLists.txt", '''
        _bamboo_get_project_defaults("${_owner_dir}" _defaults _defaults_set)
        _bamboo_get_project_parameter("${_owner_dir}" sample-check NAMESPACE _parameter _parameter_set)
        if(_defaults_set OR _parameter_set OR NOT "${_defaults}" STREQUAL "" OR NOT "${_parameter}" STREQUAL "")
            message(FATAL_ERROR "An unconfigured project reported configured state.")
        endif()
    ''')
    bamboo_test.configure(source, build, compiler=False)


if __name__ == "__main__":
    main()
