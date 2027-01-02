from pathlib import Path

import bamboo_test


def main():
    test = bamboo_test.context()
    source = test["package"] / "cmake" / "Setup.cmake"
    script = test["work"] / "compiler-selection.cmake"
    script.write_text(
        f'include([[{source}]])\n'
        '_bamboo_is_msvc_compiler(_cl cl)\n'
        'if(NOT _cl)\n  message(FATAL_ERROR "cl was not recognized")\nendif()\n'
        '_bamboo_is_msvc_compiler(_msvc_path [[C:/Program Files/VS/VC/Tools/cl.exe]])\n'
        'if(NOT _msvc_path)\n  message(FATAL_ERROR "an explicit MSVC path was not recognized")\nendif()\n'
        '_bamboo_is_msvc_compiler(_clang_cl clang-cl.exe)\n'
        'if(NOT _clang_cl)\n  message(FATAL_ERROR "clang-cl was not recognized")\nendif()\n'
        '_bamboo_is_msvc_compiler(_gnu g++)\n'
        'if(_gnu)\n  message(FATAL_ERROR "GNU was misidentified as MSVC")\nendif()\n'
        'set(CMAKE_HOST_WIN32 TRUE)\n'
        'set(CMAKE_GENERATOR Ninja)\n'
        'set(CMAKE_HOST_SYSTEM_PROCESSOR AMD64)\n'
        'set(CMAKE_BINARY_DIR [[${CMAKE_CURRENT_LIST_DIR}/gnu-selection]])\n'
        'set(CMAKE_CXX_COMPILER g++)\n'
        'set(CMAKE_CXX_COMPILER_LAUNCHER [[existing;launcher]])\n'
        'bamboo_setup()\n'
        'if(NOT CMAKE_CXX_COMPILER STREQUAL "g++" OR NOT CMAKE_CXX_COMPILER_LAUNCHER STREQUAL "existing;launcher")\n'
        '  message(FATAL_ERROR "bamboo_setup changed the explicit GNU selection or launcher")\n'
        'endif()\n'
        'if(EXISTS "${CMAKE_BINARY_DIR}/bamboo-msvc-environment.cmake")\n'
        '  message(FATAL_ERROR "bamboo_setup prepared MSVC for an explicit GNU compiler")\n'
        'endif()\n'
        'set(CMAKE_HOST_WIN32 FALSE)\n'
        'set(CMAKE_CXX_COMPILER cl)\n'
        'bamboo_setup()\n'
        'if(NOT CMAKE_CXX_COMPILER STREQUAL "cl" OR NOT CMAKE_CXX_COMPILER_LAUNCHER STREQUAL "existing;launcher")\n'
        '  message(FATAL_ERROR "bamboo_setup changed the non-Windows control")\n'
        'endif()\n'
        'set(CMAKE_HOST_WIN32 TRUE)\n'
        'set(CMAKE_GENERATOR [[Ninja Multi-Config]])\n'
        'bamboo_setup()\n'
        'if(NOT CMAKE_CXX_COMPILER STREQUAL "cl" OR NOT CMAKE_CXX_COMPILER_LAUNCHER STREQUAL "existing;launcher")\n'
        '  message(FATAL_ERROR "bamboo_setup changed the non-Ninja generator control")\n'
        'endif()\n',
        encoding="utf-8",
    )
    bamboo_test.run("Check compiler selection", [test["cmake"], "-P", script])


if __name__ == "__main__":
    main()
