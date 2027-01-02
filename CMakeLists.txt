cmake_minimum_required(VERSION 3.31)
project(Bamboo LANGUAGES NONE)

include("${CMAKE_CURRENT_LIST_DIR}/cmake/Features.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/cmake/Targets.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/cmake/Setup.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/cmake/CompilerOptions.cmake")
_bamboo_validate_feature_registry()
