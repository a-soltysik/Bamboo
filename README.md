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

bamboo_setup()
project(consumer LANGUAGES CXX)
```

Call `bamboo_setup()` after loading Bamboo and before `project()`. It is
optional and inert outside Windows x64 with the Ninja generator. On supported
MSVC builds it prepares the environment for separate configure and build
processes while preserving compiler and toolchain selections. The immutable
consumer pin is pending the B25 adoption review.

## Configure a consumer

Call `bamboo_configure_project()` before registering targets and
`bamboo_configure_target()` after creating each target. `warnings` and
`warnings-as-errors` are independently selectable project or target features.
Both apply privately to C++ and NVIDIA CUDA compilation, never to C. Warning
flags follow the approved compiler baseline in Bamboo; the escalation feature
adds only the compiler's error-on-warning option.

```cmake
project(consumer LANGUAGES CXX CUDA)
bamboo_configure_project(FEATURES warnings warnings-as-errors)

add_library(core STATIC core.cpp kernel.cu)
bamboo_configure_target(core)

# Keep consumer flags separate from the warnings features.
bamboo_compile_options(core PRIVATE
    MSVC /fp:fast
    GCC -ffast-math
    CLANG -ffast-math
    NVCC --use_fast_math
    NVCC_HOST_MSVC /fp:fast
    NVCC_HOST_GCC -ffast-math
)
```

This example enables CUDA for the mixed target. A pure C++ consumer can use
`project(consumer LANGUAGES CXX)` and omit the CUDA selectors and CUDA target
sources.

`bamboo_compile_options(<target> <PRIVATE|PUBLIC|INTERFACE> ...)` requires one
visibility directly after the target. Its selectors are `MSVC`, `GCC` and
`CLANG` for C++ compilation, `NVCC` for CUDA compilation, and
`NVCC_HOST_MSVC` or `NVCC_HOST_GCC` for the host compiler used by NVCC. Only the
matching compiler and language receive each option. Use separate calls for
different visibility. C options remain under consumer control.

`warnings` uses `/W4` plus the approved additional diagnostics on MSVC, the
approved C++ warning lists on GCC and Clang, and the NVCC plus matching host
warning lists for CUDA. `warnings-as-errors` is independent and adds `/WX`,
`-Werror`, or `--Werror=all-warnings` with the corresponding host escalation.
Both features are private to each selected target; exclude only
`warnings-as-errors` to keep warnings without escalation.

See [`LICENSE`](LICENSE) for the MIT license.

## Development

The standalone suite requires CMake and CTest 3.31 or newer, Ninja, Python 3,
and a local CPM-compatible module. Set `BAMBOO_TEST_CPM_MODULE` to that file;
Bamboo does not pin a CPM version for consumers. The shared presets select the
host compiler and test cases. The Linux CPU example is:

```sh
export BAMBOO_TEST_CPM_MODULE=/path/to/CPM.cmake
cd tests
cmake --list-presets
ctest --list-presets
cmake --preset linux-gcc
ctest --preset linux-gcc --parallel
```

Use `windows-msvc` or `linux-clang` for those CPU toolchains. The CUDA presets
also require CUDA Toolkit 13.5.1 and build a mixed C++/CUDA consumer without
running its kernel:

```sh
cmake --preset linux-gcc-cuda
ctest --preset linux-gcc-cuda --parallel
```

`windows-msvc-cuda` is the corresponding Windows preset. `local-gpu` selects
the native CUDA architecture for physical GPU diagnostics. All preset build
trees are under `build/<preset-name>/`. On Windows, start from a shell with
the MSVC environment initialized, or call `bamboo_setup()` before the
consumer's `project()` to test from plain PowerShell.

The original direct commands from the repository root remain available:

```sh
cmake -S tests -B build/tests -G Ninja -DBAMBOO_TEST_CPM_MODULE=/path/to/CPM.cmake
ctest --test-dir build/tests -N
ctest --test-dir build/tests --output-on-failure --no-tests=error
```

For direct runs, pass `-DBAMBOO_TEST_CXX_COMPILER=/path/to/c++` when the shell
does not select the consumer compiler.
