# Bamboo

Bamboo is a reusable CMake package. It requires CMake 3.31 or newer.

## Load the package

Load Bamboo through the consumer's CPM bootstrap before configuring the
consumer project. Pin the reviewed Bamboo revision with `GIT_TAG`:

```cmake
include("${CMAKE_CURRENT_LIST_DIR}/cmake/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    GITHUB_REPOSITORY a-soltysik/Bamboo
    GIT_TAG <reviewed-commit-sha>
)

project(consumer LANGUAGES CXX)
```

The immutable consumer pin is pending the B25 adoption review.

## Configure a consumer

Call `bamboo_configure_project()` before registering targets and
`bamboo_configure_target()` after creating each target. Feature names and
options are documented as features are added. This version does not yet include
production features.

```cmake
project(consumer LANGUAGES CXX)
bamboo_configure_project()

add_library(core INTERFACE)
bamboo_configure_target(core)
```

See [`LICENSE`](LICENSE) for the MIT license.

## Development

The standalone suite requires Python 3. Package integration cases also require
a C++ compiler and a local CPM-compatible module. Set `BAMBOO_TEST_CPM_MODULE`
to that file; Bamboo does not pin or download a CPM version.

```sh
cmake -S tests -B build/tests -G Ninja -DBAMBOO_TEST_CPM_MODULE=/path/to/CPM.cmake
ctest --test-dir build/tests -N
ctest --test-dir build/tests --output-on-failure --no-tests=error
```

Pass the consumer compiler explicitly when the shell does not select one:

```sh
cmake -S tests -B build/tests -G Ninja -DBAMBOO_TEST_CXX_COMPILER=/path/to/c++
```
