if(NOT BAMBOO_TEST_CPM_MODULE OR NOT EXISTS "${BAMBOO_TEST_CPM_MODULE}" OR IS_DIRECTORY "${BAMBOO_TEST_CPM_MODULE}")
    message(FATAL_ERROR "Test dependency CPM module is missing or invalid at '${BAMBOO_TEST_CPM_MODULE}'; set BAMBOO_TEST_CPM_MODULE to a local CPM-compatible .cmake file.")
endif()
include("${BAMBOO_TEST_CPM_MODULE}")
