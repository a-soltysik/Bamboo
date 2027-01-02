import json
from pathlib import Path
import shutil

import bamboo_test


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def make_suite(name, registrations, existing=(), directories=()):
    test = bamboo_test.context()
    source = test["work"] / "registration" / name / "source"
    build = test["work"] / "registration" / name / "build"
    source.mkdir(parents=True, exist_ok=True)
    for relative in existing:
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# registered fixture\n", encoding="utf-8")
    for relative in directories:
        (source / relative).mkdir(parents=True, exist_ok=True)
    (source / "CMakeLists.txt").write_text(
        "\n".join([
            "cmake_minimum_required(VERSION 3.31)",
            "project(RegistrationFixture LANGUAGES NONE)",
            "enable_testing()",
            "find_package(Python3 REQUIRED COMPONENTS Interpreter)",
            f'include([=[{(test["source"] / "support" / "Registration.cmake").as_posix()}]=])',
            *registrations,
            "",
        ]),
        encoding="utf-8",
    )
    return source, build


def registration(path, labels=()):
    suffix = "" if not labels else " LABELS " + " ".join(labels)
    return f"bamboo_add_test([=[{path}]=]{suffix})"


def suite_json(build):
    output = bamboo_test.list_tests(build).stdout
    return json.loads(output)


def test_names(data):
    return [test["name"] for test in data["tests"]]


def labels(data, name):
    test = next(test for test in data["tests"] if test["name"] == name)
    prop = next(item for item in test["properties"] if item["name"] == "LABELS")
    return sorted(prop["value"])


def configure_failure(name, path, diagnostic, labels=(), existing=(), directories=(), repeat=False):
    calls = [registration(path, labels)]
    if repeat:
        calls.append(registration(path, ("cuda",)))
    source, build = make_suite(name, calls, existing, directories)
    result = bamboo_test.expect_failure(
        f"Reject registration fixture {name}",
        [bamboo_test.context()["cmake"], "-S", source, "-B", build, "-G", bamboo_test.context()["generator"]],
        diagnostic,
    )
    return result.stdout + result.stderr


def main():
    test = bamboo_test.context()
    valid_paths = [
        "unit/features/registration.py",
        "integration/warnings/cuda.py",
        "unit/cuda/architecture-validation.py",
        "integration/device/gpu.py",
        "integration/device/cuda-gpu.py",
    ]
    calls = [registration(valid_paths[0]), registration(valid_paths[1], ("cuda",)),
             registration(valid_paths[2]), registration(valid_paths[3], ("gpu",)),
             registration(valid_paths[4], ("cuda", "gpu"))]
    source, build = make_suite("metadata", calls, valid_paths, ("unit/features/consumer/data",))
    bamboo_test.run("Configure valid CTest registrations", [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]])
    data = suite_json(build)
    expected_names = ["unit.features.registration", "integration.warnings.cuda", "unit.cuda.architecture-validation", "integration.device.gpu", "integration.device.cuda-gpu"]
    require(test_names(data) == expected_names, f"unexpected registered tests: {test_names(data)}")
    require(labels(data, expected_names[0]) == ["features", "unit"], "kind and functionality labels changed")
    require(labels(data, expected_names[1]) == ["env-cuda", "integration", "warnings"], "explicit CUDA labels are incorrect")
    require(labels(data, expected_names[2]) == ["cuda", "unit"], "unrestricted control gained environment labels")
    require(labels(data, expected_names[3]) == ["device", "env-gpu", "integration"], "GPU-only label was not independent")
    require(labels(data, expected_names[4]) == ["device", "env-cuda", "env-gpu", "integration"], "combined environment labels are incorrect")

    selected = bamboo_test.list_tests(build, ["-L", "^env-cuda$"]).stdout
    require(test_names(json.loads(selected)) == [expected_names[1], expected_names[4]], "anchored CUDA filter selected the wrong tests")
    selected = bamboo_test.list_tests(build, ["-L", "^env-gpu$"]).stdout
    require(test_names(json.loads(selected)) == [expected_names[3], expected_names[4]], "GPU filter did not select both GPU cases")

    # Path structure and spelling fail during suite configuration, before add_test().
    for path in ("unit/registration.py", "unit/features/registry/registration.py"):
        output = configure_failure("depth-" + str(len(path)), path, ["must have exactly", "<unit|integration>"])
        require(path in output, f"path-depth diagnostic omitted {path}")
    bad_paths = [
        ("unit/Features/registration.py", "Features"),
        ("unit/features/ConflictSymmetry.py", "ConflictSymmetry"),
        ("unit/features/conflict_symmetry.py", "conflict_symmetry"),
        ("unit/features/conflict.symmetry.py", "conflict.symmetry"),
        ("unit/features/conflict--symmetry.py", "conflict--symmetry"),
        ("unit/features/2conflicts.py", "2conflicts"),
    ]
    for path, invalid in bad_paths:
        output = configure_failure("name-" + invalid.replace(".", "dot"), path, [path, invalid, "lowercase words"])
        require(path in output, f"invalid-name diagnostic omitted {path}")

    for functionality in ("unit", "integration", "env-cuda", "env-future"):
        path = f"unit/{functionality}/validation.py"
        output = configure_failure("reserved-" + functionality, path, ["reserved functionality", "choose a non-reserved"], existing=(path,))
        require(functionality in output, f"reserved-name diagnostic omitted {functionality}")
        allowed = f"unit/features/{functionality}.py"
        valid_source, valid_build = make_suite("behavior-" + functionality, [registration(allowed)], (allowed,))
        bamboo_test.run("Accept reserved spelling as behavior", [test["cmake"], "-S", valid_source, "-B", valid_build, "-G", test["generator"]])
        valid_data = suite_json(valid_build)
        require(labels(valid_data, f"unit.features.{functionality}") == ["features", "unit"], "behavior text changed kind/functionality labels")
    control = "unit/cuda/validation.py"
    control_source, control_build = make_suite("cuda-functionality", [registration(control)], (control,))
    bamboo_test.run("Accept CUDA functionality control", [test["cmake"], "-S", control_source, "-B", control_build, "-G", test["generator"]])

    path = "unit/features/registration.py"
    configure_failure("missing-script", path, [path, "does not exist", "create the script"])
    configure_failure("directory-script", path, [path, "is a directory", "existing", ".py script"], directories=(path,))
    output = configure_failure("duplicate-script", path, [path, "duplicates", "unit.features.registration", "register each", "CTest name once"], existing=(path,), repeat=True)
    require(path in output, "duplicate diagnostic omitted the script path")

    for invalid in ("cdua",):
        path = "integration/warnings/cuda.py"
        for requested in ((invalid,), ("cuda", invalid)):
            output = configure_failure("label-" + "-".join(requested), path, [path, invalid, "registered labels"], requested, (path,))
            require("cuda" in output, "unknown-label diagnostic omitted the valid CUDA label")

    for requested in (("windows", "linux"), ("msvc", "gcc"), ("msvc", "clang"), ("gcc", "clang")):
        path = "unit/features/registration.py"
        category = "platform" if requested[0] in ("windows", "linux") else "compiler"
        output = configure_failure("conflict-" + "-".join(requested), path, [path, category, *requested], requested, (path,))
        require("conflicting" in output, "environment conflict diagnostic omitted its reason")

    accepted = [(), ("windows",), ("gcc",), ("linux", "gcc", "cuda", "gpu")]
    for index, requested in enumerate(accepted):
        path = f"unit/features/accepted-{index}.py"
        accepted_source, accepted_build = make_suite("accepted-" + str(index), [registration(path, requested)], (path,))
        bamboo_test.run("Accept environment labels", [test["cmake"], "-S", accepted_source, "-B", accepted_build, "-G", test["generator"]])
        actual = labels(suite_json(accepted_build), f"unit.features.accepted-{index}")
        expected = sorted(["unit", "features"] + [f"env-{label}" for label in requested])
        require(actual == expected, f"environment labels {requested} produced {actual}")


if __name__ == "__main__":
    main()
