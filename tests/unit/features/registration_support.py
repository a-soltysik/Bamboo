import bamboo_test


def project(name, declarations):
    test = bamboo_test.context()
    source = test["work"] / "features" / name / "source"
    build = test["work"] / "features" / name / "build"
    source.mkdir(parents=True, exist_ok=True)
    feature_module = test["package"] / "cmake" / "Features.cmake"
    cmake = f'''cmake_minimum_required(VERSION 3.31)
project(FeatureRegistrationFixture LANGUAGES NONE)
include([=[{feature_module.as_posix()}]=])
function(_bamboo_test_apply)
    file(WRITE "${{CMAKE_BINARY_DIR}}/apply-called.txt" "yes")
endfunction()
function(_bamboo_test_validate)
    file(WRITE "${{CMAKE_BINARY_DIR}}/validate-called.txt" "yes")
endfunction()
{declarations}
'''
    (source / "CMakeLists.txt").write_text(cmake, encoding="utf-8")
    return source, build


def configure(name, declarations):
    source, build = project(name, declarations)
    bamboo_test.configure(source, build, compiler=False)
    if (build / "apply-called.txt").exists() or (build / "validate-called.txt").exists():
        raise AssertionError("Feature registration invoked a callback.")
    return build


def reject(name, declarations, expected):
    test = bamboo_test.context()
    source, build = project(name, declarations)
    command = [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]]
    if test["platform"]:
        command.extend(["-A", test["platform"]])
    bamboo_test.expect_failure(f"Reject feature registration {name}", command, expected)
    if (build / "apply-called.txt").exists() or (build / "validate-called.txt").exists():
        raise AssertionError("A rejected feature registration invoked a callback.")


def declaration(name="a", scope="PROJECT", types=None, conflicts=(), apply="_bamboo_test_apply", validate=None):
    parts = ["_bamboo_register_feature(", f"    NAME [=[{name}]=]", f"    SCOPE {scope}"]
    if types is not None:
        parts.append("    TARGET_TYPES " + " ".join(types))
    if conflicts:
        parts.append("    CONFLICTS " + " ".join(conflicts))
    if apply is not None:
        parts.append(f"    APPLY {apply}")
    if validate is not None:
        parts.append(f"    VALIDATE {validate}")
    parts.append(")")
    return "\n".join(parts)
