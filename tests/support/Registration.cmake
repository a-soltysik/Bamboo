set(_BAMBOO_TEST_ENVIRONMENT_LABELS windows linux msvc gcc clang cuda gpu)

function(bamboo_add_test script)
    cmake_parse_arguments(PARSE_ARGV 1 arg "" "" "LABELS")
    if(arg_UNPARSED_ARGUMENTS OR arg_KEYWORDS_MISSING_VALUES)
        message(FATAL_ERROR "Test '${script}' has invalid arguments; use LABELS followed by registered environment labels.")
    endif()
    if(NOT "${script}" MATCHES "^([^/]+)/([^/]+)/([^/]+)\\.py$")
        message(FATAL_ERROR "Test path '${script}' must have exactly the form <unit|integration>/<functionality>/<behavior>.py.")
    endif()
    set(_kind "${CMAKE_MATCH_1}")
    set(_functionality "${CMAKE_MATCH_2}")
    set(_behavior "${CMAKE_MATCH_3}")
    if(NOT _kind MATCHES "^(unit|integration)$")
        message(FATAL_ERROR "Test path '${script}' has invalid kind '${_kind}'; use unit or integration.")
    endif()
    foreach(_component IN ITEMS _functionality _behavior)
        if(NOT "${${_component}}" MATCHES "^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
            message(FATAL_ERROR "Test path '${script}' has invalid component '${${_component}}'; use lowercase words separated by single hyphens, starting with a letter.")
        endif()
    endforeach()
    if(_functionality MATCHES "^(unit|integration)$|^env-")
        message(FATAL_ERROR "Test path '${script}' uses reserved functionality '${_functionality}'; choose a non-reserved functionality name.")
    endif()

    set(_test_name "${_kind}.${_functionality}.${_behavior}")
    get_property(_registered_tests DIRECTORY PROPERTY TESTS)
    if(_test_name IN_LIST _registered_tests)
        message(FATAL_ERROR "Test path '${script}' duplicates '${_test_name}'; register each CTest name once.")
    endif()
    set(_test_script "${PROJECT_SOURCE_DIR}/${script}")
    if(IS_DIRECTORY "${_test_script}")
        message(FATAL_ERROR "Test path '${script}' is a directory; register an existing .py script.")
    elseif(NOT EXISTS "${_test_script}")
        message(FATAL_ERROR "Test path '${script}' does not exist; create the script under tests/ before registering it.")
    endif()

    set(_labels "${_kind}" "${_functionality}")
    set(_environments "${arg_LABELS}")
    list(REMOVE_DUPLICATES _environments)
    foreach(_label IN LISTS _environments)
        if(NOT _label IN_LIST _BAMBOO_TEST_ENVIRONMENT_LABELS)
            message(FATAL_ERROR "Test path '${script}' has unknown environment label '${_label}'; registered labels: ${_BAMBOO_TEST_ENVIRONMENT_LABELS}.")
        endif()
    endforeach()
    foreach(_category IN ITEMS platform compiler)
        if(_category STREQUAL "platform")
            set(_pattern "^(windows|linux)$")
        else()
            set(_pattern "^(msvc|gcc|clang)$")
        endif()
        set(_selected "${_environments}")
        list(FILTER _selected INCLUDE REGEX "${_pattern}")
        list(REMOVE_DUPLICATES _selected)
        list(LENGTH _selected _count)
        if(_count GREATER 1)
            string(JOIN " and " _conflicts ${_selected})
            message(FATAL_ERROR "Test path '${script}' has conflicting ${_category} labels '${_conflicts}'; select at most one ${_category}.")
        endif()
    endforeach()
    foreach(_label IN LISTS _environments)
        list(APPEND _labels "env-${_label}")
    endforeach()

    add_test(NAME "${_test_name}" COMMAND
        "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/bamboo_test.py"
        --case "${_test_script}"
        --package-source "${BAMBOO_TEST_PACKAGE_SOURCE}"
        --generator "${CMAKE_GENERATOR}"
        --generator-platform "${CMAKE_GENERATOR_PLATFORM}"
        --cmake "${CMAKE_COMMAND}"
        --ctest "${CMAKE_CTEST_COMMAND}"
        --cxx-compiler "${BAMBOO_TEST_CXX_COMPILER}"
        --cuda-compiler "${BAMBOO_TEST_CUDA_COMPILER}"
        --cuda-host-compiler "${BAMBOO_TEST_CUDA_HOST_COMPILER}"
        --cuda-architectures "${BAMBOO_TEST_CUDA_ARCHITECTURES}"
        --cpm-module "${BAMBOO_TEST_CPM_MODULE}"
    )
    set_tests_properties("${_test_name}" PROPERTIES
        LABELS "${_labels}"
        WORKING_DIRECTORY "${PROJECT_BINARY_DIR}"
    )
endfunction()
