import bamboo_test


def main():
    test = bamboo_test.context()
    archive, digest = bamboo_test.make_archive()
    source = test["work"] / "consumer"
    source.mkdir()
    (source / "CMakeLists.txt").write_text(
        "\n".join([
            "cmake_minimum_required(VERSION 3.31)",
            "project(BadChecksum LANGUAGES NONE)",
            'include("${BAMBOO_TEST_SOURCE_DIR}/integration/package/consumer/CPM.cmake")',
            'CPMAddPackage(NAME Bamboo URL "${BAMBOO_TEST_ARCHIVE}" URL_HASH "SHA256=${BAMBOO_EXPECTED_SHA256}")',
        ]),
        encoding="utf-8",
    )
    bad = [test["cmake"], "-S", source, "-B", test["work"] / "bad-build", "-G", test["generator"]]
    if test["platform"]:
        bad.extend(["-A", test["platform"]])
    bad += [
           f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}", f"-DBAMBOO_TEST_CPM_MODULE={test['cpm_module']}",
           f"-DBAMBOO_TEST_ARCHIVE={archive.as_posix()}", "-DBAMBOO_EXPECTED_SHA256=" + "0" * 64]
    bamboo_test.expect_failure("Reject an altered package archive checksum", bad, ["SHA256", "0" * 64])

    good = [test["cmake"], "-S", source, "-B", test["work"] / "good-build", "-G", test["generator"]]
    if test["platform"]:
        good.extend(["-A", test["platform"]])
    good += [
            f"-DBAMBOO_TEST_SOURCE_DIR={test['source'].as_posix()}", f"-DBAMBOO_TEST_CPM_MODULE={test['cpm_module']}",
            f"-DBAMBOO_TEST_ARCHIVE={archive.as_posix()}", f"-DBAMBOO_EXPECTED_SHA256={digest}"]
    bamboo_test.run("Accept the verified archive checksum control", good)
