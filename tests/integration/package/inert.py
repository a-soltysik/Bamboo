import json
from pathlib import Path
import shutil

import bamboo_test


def compiler_identity(build, selected):
    cache = (build / "CMakeCache.txt").read_text(encoding="utf-8").splitlines()
    compiler_id = next(line.split("=", 1)[1] for line in cache if line.startswith("CMAKE_CXX_COMPILER_ID:"))
    compiler = next(line.split("=", 1)[1] for line in cache if line.startswith("CMAKE_CXX_COMPILER:"))
    expected = {"cl": "MSVC", "cl.exe": "MSVC", "g++": "GNU", "clang++": "Clang"}.get(Path(selected).name.lower())
    if expected and compiler_id != expected:
        raise AssertionError(f"Selected compiler {selected} resolved to {compiler_id}, expected {expected}.")
    return f"{compiler_id}: {compiler}"


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    source = test["work"] / "consumer"
    shutil.copytree(test["source"] / "integration" / "package" / "consumer" / "basic", source)
    identities = []
    for standard in (23, 20):
        lists = []
        for state, load in (("before", "OFF"), ("after", "ON")):
            build = test["work"] / f"build-{standard}-{state}"
            bamboo_test.configure(source, build, [f"-DBAMBOO_EXPECTED_STANDARD={standard}", f"-DBAMBOO_LOAD_PACKAGE={load}"])
            identities.append(compiler_identity(build, test["cxx"]))
            data = json.loads(bamboo_test.list_tests(build).stdout)
            names = [entry["name"] for entry in data["tests"]]
            if names != ["consumer.existing", "consumer.package"]:
                raise AssertionError(f"Consumer tests changed {state} Bamboo load: {names}")
            lists.append(names)
            bamboo_test.build(build)
            bamboo_test.ctest(build)
        if lists[0] != lists[1]:
            raise AssertionError("Loading Bamboo changed the consumer's test list.")
    debug_build = test["work"] / "build-23-before"
    debug_cache = (debug_build / "CMakeCache.txt").read_text(encoding="utf-8").splitlines()
    if next(line.split("=", 1)[1] for line in debug_cache if line.startswith("CMAKE_BUILD_TYPE:")) != "Debug":
        raise AssertionError("The default test consumer build type is not Debug.")
    release_build = test["work"] / "build-release"
    bamboo_test.configure(source, release_build, ("-DCMAKE_BUILD_TYPE=Release",))
    release_cache = (release_build / "CMakeCache.txt").read_text(encoding="utf-8").splitlines()
    if next(line.split("=", 1)[1] for line in release_cache if line.startswith("CMAKE_BUILD_TYPE:")) != "Release":
        raise AssertionError("The test consumer did not preserve its Release override.")
    identities.append(compiler_identity(release_build, test["cxx"]))
    (test["work"] / "compiler-evidence.txt").write_text("\n".join(identities), encoding="utf-8")


if __name__ == "__main__":
    main()
