from textwrap import dedent

import bamboo_test


def main():
    test = bamboo_test.context()
    source = test["work"] / "target-state" / "source"
    build = test["work"] / "target-state" / "build"
    source.mkdir(parents=True)
    (source / "CMakeLists.txt").write_text(dedent('''
        cmake_minimum_required(VERSION 3.31)
        project(TargetState LANGUAGES NONE)
        include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Features.cmake")
        include("${BAMBOO_TEST_PACKAGE_SOURCE}/cmake/Targets.cmake")

        add_custom_target(target-a)
        add_custom_target(target-b)
        add_custom_target(target-empty)
        add_custom_target(target-unregistered)
        set(_project_dir "${CMAKE_CURRENT_SOURCE_DIR}")
        _bamboo_register_project_target("${_project_dir}" target-a)
        _bamboo_register_project_target("${_project_dir}" target-b)
        _bamboo_register_project_target("${_project_dir}" target-empty)
        _bamboo_set_target_features(target-a "a;b")
        _bamboo_set_target_exclusions(target-a "b")
        _bamboo_set_target_features(target-b "c")
        _bamboo_set_target_exclusions(target-b "a;c")
        _bamboo_set_target_features(target-empty "")
        _bamboo_set_target_exclusions(target-empty "")
        add_subdirectory(reader)

        _bamboo_get_project_targets("${_project_dir}" _targets _targets_set)
        if(NOT _targets_set OR NOT _targets STREQUAL "target-a;target-b;target-empty")
            message(FATAL_ERROR "Registered project target list is incorrect: ${_targets}.")
        endif()
        if(DEFINED CACHE{_BAMBOO_PROJECT_REGISTERED_TARGETS} OR DEFINED CACHE{_BAMBOO_TARGET_LOCAL_FEATURES})
            message(FATAL_ERROR "Bamboo target state leaked into CMakeCache.txt.")
        endif()
    '''), encoding="utf-8")
    reader = source / "reader"
    reader.mkdir()
    (reader / "CMakeLists.txt").write_text(dedent('''
        foreach(_target IN ITEMS target-a target-b target-empty target-unregistered)
            _bamboo_is_target_registered(${_target} _registered)
            _bamboo_get_target_features(${_target} _features _features_set)
            _bamboo_get_target_exclusions(${_target} _exclusions _exclusions_set)
            if(_target STREQUAL "target-unregistered")
                if(_registered OR _features_set OR _exclusions_set OR NOT "${_features}" STREQUAL "" OR NOT "${_exclusions}" STREQUAL "")
                    message(FATAL_ERROR "Unregistered target received state.")
                endif()
            elseif(NOT _registered)
                message(FATAL_ERROR "Registered target '${_target}' lost its registration state.")
            endif()
        endforeach()

        _bamboo_get_target_features(target-a _features _set)
        _bamboo_get_target_exclusions(target-a _exclusions _exclusions_set)
        if(NOT _set OR NOT _exclusions_set OR NOT _features STREQUAL "a;b" OR NOT _exclusions STREQUAL "b")
            message(FATAL_ERROR "Target A feature state is incorrect.")
        endif()
        _bamboo_get_target_features(target-b _features _set)
        _bamboo_get_target_exclusions(target-b _exclusions _exclusions_set)
        if(NOT _set OR NOT _exclusions_set OR NOT _features STREQUAL "c" OR NOT _exclusions STREQUAL "a;c")
            message(FATAL_ERROR "Target B feature state leaked from its sibling.")
        endif()
        _bamboo_get_target_features(target-empty _features _set)
        _bamboo_get_target_exclusions(target-empty _exclusions _exclusions_set)
        if(NOT _set OR NOT _exclusions_set OR NOT "${_features}" STREQUAL "" OR NOT "${_exclusions}" STREQUAL "")
            message(FATAL_ERROR "Registered target with empty selections is indistinguishable from an unset target.")
        endif()
    '''), encoding="utf-8")
    bamboo_test.configure(source, build, compiler=False)


if __name__ == "__main__":
    main()
