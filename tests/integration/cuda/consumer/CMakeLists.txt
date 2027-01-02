cmake_minimum_required(VERSION 3.31)
project(BambooMixedCuda LANGUAGES CXX CUDA)

include("${BAMBOO_TEST_SOURCE_DIR}/integration/package/consumer/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    URL "${BAMBOO_TEST_ARCHIVE}"
    URL_HASH "SHA256=${BAMBOO_TEST_ARCHIVE_SHA256}"
)

if(NOT CMAKE_CUDA_COMPILER_ID STREQUAL "NVIDIA")
    message(FATAL_ERROR "The mixed consumer must use the NVIDIA CUDA compiler, got '${CMAKE_CUDA_COMPILER_ID}'.")
endif()
if(NOT CMAKE_CXX_COMPILER_ID MATCHES "^(GNU|MSVC)$")
    message(FATAL_ERROR "The mixed consumer must use GNU or MSVC for C++, got '${CMAKE_CXX_COMPILER_ID}'.")
endif()
get_filename_component(_cxx_compiler_name "${CMAKE_CXX_COMPILER}" NAME)
get_filename_component(_cuda_host_compiler_name "${CMAKE_CUDA_HOST_COMPILER}" NAME)
if(NOT _cuda_host_compiler_name STREQUAL _cxx_compiler_name)
    message(FATAL_ERROR "NVCC host compiler '${CMAKE_CUDA_HOST_COMPILER}' does not match C++ compiler '${CMAKE_CXX_COMPILER}'.")
endif()
if(NOT CMAKE_CUDA_ARCHITECTURES STREQUAL "89")
    message(FATAL_ERROR "The mixed consumer must compile for architecture 89, got '${CMAKE_CUDA_ARCHITECTURES}'.")
endif()
file(WRITE "${CMAKE_BINARY_DIR}/compiler-identities.txt" "CXX_ID=${CMAKE_CXX_COMPILER_ID}\nCXX_COMPILER=${CMAKE_CXX_COMPILER}\nCUDA_ID=${CMAKE_CUDA_COMPILER_ID}\nCUDA_COMPILER=${CMAKE_CUDA_COMPILER}\nCUDA_HOST_COMPILER=${CMAKE_CUDA_HOST_COMPILER}\n")

add_executable(mixed-cuda main.cpp Kernel.cu)
set_target_properties(mixed-cuda PROPERTIES
    CXX_STANDARD 23
    CXX_STANDARD_REQUIRED ON
    CXX_EXTENSIONS OFF
    CUDA_STANDARD 20
    CUDA_STANDARD_REQUIRED ON
    CUDA_EXTENSIONS OFF
    CUDA_RUNTIME_LIBRARY Static
)

get_target_property(_cxx_standard mixed-cuda CXX_STANDARD)
get_target_property(_cxx_required mixed-cuda CXX_STANDARD_REQUIRED)
get_target_property(_cxx_extensions mixed-cuda CXX_EXTENSIONS)
if(NOT _cxx_standard EQUAL 23 OR NOT _cxx_required OR _cxx_extensions)
    message(FATAL_ERROR "The C++ consumer target must require standard C++23 without extensions.")
endif()
get_target_property(_cuda_standard mixed-cuda CUDA_STANDARD)
get_target_property(_cuda_required mixed-cuda CUDA_STANDARD_REQUIRED)
get_target_property(_cuda_extensions mixed-cuda CUDA_EXTENSIONS)
if(NOT _cuda_standard EQUAL 20 OR NOT _cuda_required OR _cuda_extensions)
    message(FATAL_ERROR "The CUDA consumer target must require standard C++20 without extensions.")
endif()
get_target_property(_architectures mixed-cuda CUDA_ARCHITECTURES)
if(NOT _architectures STREQUAL "89")
    message(FATAL_ERROR "The mixed consumer target must compile for architecture 89.")
endif()
get_target_property(_runtime mixed-cuda CUDA_RUNTIME_LIBRARY)
if(NOT _runtime STREQUAL "Static")
    message(FATAL_ERROR "The mixed consumer must use the static CUDA Runtime.")
endif()
