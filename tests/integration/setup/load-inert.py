from pathlib import Path

import bamboo_test


def main():
    test = bamboo_test.context()
    source = test["source"] / "integration" / "setup" / "consumer"
    build = test["work"] / "load only"
    bamboo_test.configure(source, build, extra=("-DBAMBOO_SETUP_LOAD_ONLY=ON",), compiler=False)
    if (build / "setup-load-state.txt").read_text(encoding="utf-8") != "loaded-inertly":
        raise AssertionError("Loading the package did not reach the inert setup control.")
    if (build / "bamboo-msvc-environment.cmake").exists() or (build / "setup-launchers.txt").exists():
        raise AssertionError("Loading the package prepared MSVC or installed a compiler launcher.")
    for path in (build / "CMakeCache.txt",):
        if "CMAKE_CXX_COMPILER:" in path.read_text(encoding="utf-8"):
            raise AssertionError("Loading the package discovered a C++ compiler.")


if __name__ == "__main__":
    main()
