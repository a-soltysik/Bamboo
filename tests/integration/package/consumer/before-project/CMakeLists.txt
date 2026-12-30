cmake_minimum_required(VERSION 3.31)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
include("${BAMBOO_TEST_SOURCE_DIR}/integration/package/consumer/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    URL "${BAMBOO_TEST_ARCHIVE}"
    URL_HASH "SHA256=${BAMBOO_TEST_ARCHIVE_SHA256}"
)
if(CMAKE_CXX_COMPILER_LOADED)
    message(FATAL_ERROR "Bamboo enabled C++ before the consumer project().")
endif()
project(PackageBeforeProject LANGUAGES CXX)
if(NOT CMAKE_CXX_COMPILER_LOADED OR NOT CMAKE_CXX_STANDARD STREQUAL "23")
    message(FATAL_ERROR "The consumer did not enable its selected C++ compiler and standard after Bamboo loaded.")
endif()
enable_testing()
add_executable(package-consumer main.cpp)
add_test(NAME consumer.package COMMAND package-consumer)
