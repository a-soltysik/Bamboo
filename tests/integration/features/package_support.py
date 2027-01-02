import os
from pathlib import Path

import bamboo_test


def project(name, body):
    test = bamboo_test.context()
    source = test["work"] / "features-package" / name / "source"
    build = test["work"] / "features-package" / name / "build"
    source.mkdir(parents=True, exist_ok=True)
    cmake = f'''cmake_minimum_required(VERSION 3.31)
project(FeatureConsumer LANGUAGES NONE)
include("${{BAMBOO_TEST_SOURCE_DIR}}/integration/package/consumer/CPM.cmake")
CPMAddPackage(
    NAME Bamboo
    URL "${{BAMBOO_TEST_ARCHIVE}}"
    URL_HASH "SHA256=${{BAMBOO_TEST_ARCHIVE_SHA256}}"
)
{body}
'''
    (source / "CMakeLists.txt").write_text(cmake, encoding="utf-8")
    return source, build


def configure(name, body):
    bamboo_test.make_archive()
    source, build = project(name, body)
    bamboo_test.configure(source, build, compiler=False)
    return source, build


def reject(name, body, expected):
    bamboo_test.make_archive()
    test = bamboo_test.context()
    source, build = project(name, body)
    command = [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]]
    if test["platform"]:
        command.extend(["-A", test["platform"]])
    command.extend([
        f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}",
        f"-DBAMBOO_TEST_CPM_MODULE={test['cpm_module']}",
        f"-DBAMBOO_TEST_ARCHIVE={Path(os.environ['BAMBOO_TEST_ARCHIVE']).as_posix()}",
        f"-DBAMBOO_TEST_ARCHIVE_SHA256={os.environ['BAMBOO_TEST_ARCHIVE_SHA256']}",
    ])
    bamboo_test.expect_failure(f"Reject package feature registration {name}", command, expected)
