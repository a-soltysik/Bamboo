import targets_support


def feature(name, scope="BOTH", types=None, conflicts=(), validate=None):
    if types is None and scope in ("BOTH", "TARGET"):
        types = ["${_BAMBOO_ALL_TARGETS}"]
    return targets_support.declaration(name, scope, types, conflicts, validate)


def validate_registry():
    return "_bamboo_validate_feature_registry()"


def effective(target, names):
    expected = ";".join(names)
    return "\n".join([
        f"_bamboo_get_target_effective_features({target} _effective_{target})",
        f'if(NOT "${{_effective_{target}}}" STREQUAL "{expected}")',
        f'    message(FATAL_ERROR "Target {target} effective features: ${{_effective_{target}}}.")',
        "endif()",
        f'file(APPEND "${{CMAKE_BINARY_DIR}}/expected-applications.txt" "{len(names)}\\n")',
    ])


def project_effective(names):
    expected = ";".join(names)
    return "\n".join([
        '_bamboo_get_project_effective_features("${PROJECT_SOURCE_DIR}" _project_effective)',
        f'if(NOT "${{_project_effective}}" STREQUAL "{expected}")',
        '    message(FATAL_ERROR "Project effective features: ${_project_effective}.")',
        "endif()",
        f'file(APPEND "${{CMAKE_BINARY_DIR}}/expected-applications.txt" "{len(names)}\\n")',
    ])


def configure(name, body, children=None, languages="NONE"):
    source, build = targets_support.configure(name, body, children, languages, expect_apply=None)
    expected_path = build / "expected-applications.txt"
    expected = sum(int(count) for count in expected_path.read_text(encoding="utf-8").splitlines()) if expected_path.exists() else 0
    actual_path = build / "apply-called.txt"
    actual = len(actual_path.read_text(encoding="utf-8").splitlines()) if actual_path.exists() else 0
    if actual != expected:
        raise AssertionError(f"Expected {expected} feature applications in {name}, observed {actual}.")
    return source, build


def reject(name, body, expected, children=None, languages="NONE"):
    return targets_support.reject(name, body, expected, children, languages)
