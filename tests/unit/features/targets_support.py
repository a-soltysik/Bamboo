import bamboo_test
import registration_support


def project(name, body, children=None, languages="NONE"):
    test = bamboo_test.context()
    source = test["work"] / "targets" / name / "source"
    build = test["work"] / "targets" / name / "build"
    source.mkdir(parents=True, exist_ok=True)
    feature_module = test["package"] / "cmake" / "Features.cmake"
    targets_module = test["package"] / "cmake" / "Targets.cmake"
    cmake = f'''cmake_minimum_required(VERSION 3.31)
project(TargetRegistrationFixture LANGUAGES {languages})
include([=[{feature_module.as_posix()}]=])
include([=[{targets_module.as_posix()}]=])
function(_bamboo_test_apply)
    file(APPEND "${{CMAKE_BINARY_DIR}}/apply-called.txt" "${{ARGC}}:${{ARGV}}\\n")
endfunction()
function(_bamboo_test_validate)
    file(APPEND "${{CMAKE_BINARY_DIR}}/validate-called.txt" "${{ARGC}}:${{ARGV}}\\n")
endfunction()
{body}
'''
    (source / "CMakeLists.txt").write_text(cmake, encoding="utf-8")
    for relative, content in (children or {}).items():
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return source, build


def declaration(name="a", scope="BOTH", types=None, conflicts=(), validate=None):
    return registration_support.declaration(name, scope, types, conflicts, apply="_bamboo_test_apply", validate=validate)


def configure(name, body, children=None, languages="NONE", expect_apply=False):
    source, build = project(name, body, children, languages)
    bamboo_test.configure(source, build, compiler=languages != "NONE")
    if expect_apply is not None and expect_apply != (build / "apply-called.txt").exists():
        raise AssertionError(f"Expected apply callback present={expect_apply} for {name}.")
    if expect_apply is not None and (build / "validate-called.txt").exists():
        raise AssertionError(f"Unexpected validation callback for {name}.")
    return source, build


def reject(name, body, expected, children=None, languages="NONE"):
    test = bamboo_test.context()
    source, build = project(name, body, children, languages)
    command = [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]]
    if test["platform"]:
        command.extend(["-A", test["platform"]])
    if languages != "NONE" and test["cxx"]:
        command.append(f"-DCMAKE_CXX_COMPILER={test['cxx']}")
    bamboo_test.expect_failure(f"Reject public registration {name}", command, expected)
    if (build / "apply-called.txt").exists() or (build / "validate-called.txt").exists():
        raise AssertionError("Rejected public registration invoked a feature callback.")
