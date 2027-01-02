cmake_minimum_required(VERSION 3.31)
project(PackageInert LANGUAGES CXX)
file(WRITE "${CMAKE_BINARY_DIR}/compiler-identity.txt" "ID=${CMAKE_CXX_COMPILER_ID}\nCOMPILER=${CMAKE_CXX_COMPILER}\n")

if(NOT DEFINED BAMBOO_EXPECTED_STANDARD)
    set(BAMBOO_EXPECTED_STANDARD 23)
endif()
set(CMAKE_CXX_STANDARD "${BAMBOO_EXPECTED_STANDARD}")
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
enable_testing()
add_test(NAME consumer.existing COMMAND "${CMAKE_COMMAND}" -E true)
if(NOT DEFINED BAMBOO_LOAD_PACKAGE)
    set(BAMBOO_LOAD_PACKAGE ON)
endif()
if(BAMBOO_LOAD_PACKAGE)
get_property(_tests_before DIRECTORY PROPERTY TESTS)
set(_standard_before "${CMAKE_CXX_STANDARD}")
set(_required_before "${CMAKE_CXX_STANDARD_REQUIRED}")
set(_extensions_before "${CMAKE_CXX_EXTENSIONS}")
set(_flags_before "${CMAKE_CXX_FLAGS}")
set(_launcher_before "${CMAKE_CXX_COMPILER_LAUNCHER}")

include("${BAMBOO_TEST_SOURCE_DIR}/integration/package/consumer/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    URL "${BAMBOO_TEST_ARCHIVE}"
    URL_HASH "SHA256=${BAMBOO_TEST_ARCHIVE_SHA256}"
)

if(NOT "${CMAKE_CXX_STANDARD}" STREQUAL "${_standard_before}" OR
   NOT "${CMAKE_CXX_STANDARD_REQUIRED}" STREQUAL "${_required_before}" OR
   NOT "${CMAKE_CXX_EXTENSIONS}" STREQUAL "${_extensions_before}" OR
   NOT "${CMAKE_CXX_FLAGS}" STREQUAL "${_flags_before}" OR
   NOT "${CMAKE_CXX_COMPILER_LAUNCHER}" STREQUAL "${_launcher_before}")
    message(FATAL_ERROR "Loading Bamboo changed the consumer's C++ settings.")
endif()
get_property(_tests_after DIRECTORY PROPERTY TESTS)
if(NOT _tests_after STREQUAL _tests_before)
    message(FATAL_ERROR "Loading Bamboo changed the consumer test list from '${_tests_before}' to '${_tests_after}'.")
endif()
if(TARGET bamboo_checks)
    message(FATAL_ERROR "Loading Bamboo added a consumer check target.")
endif()
endif()

add_executable(package-consumer main.cpp)
get_target_property(_target_standard package-consumer CXX_STANDARD)
get_target_property(_target_required package-consumer CXX_STANDARD_REQUIRED)
get_target_property(_target_extensions package-consumer CXX_EXTENSIONS)
if(NOT _target_standard STREQUAL BAMBOO_EXPECTED_STANDARD OR NOT _target_required OR _target_extensions)
    message(FATAL_ERROR "Consumer target lost its selected C++ standard settings.")
endif()
add_test(NAME consumer.package COMMAND package-consumer)
