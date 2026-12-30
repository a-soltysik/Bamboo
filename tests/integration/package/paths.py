import json
import shutil

import bamboo_test


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    fixture = test["source"] / "integration" / "package" / "consumer" / "basic"
    for source_name, build_name in (("relocated source tree", "separate build tree"), ("relocated copy", "fresh build")):
        source = test["work"] / source_name
        shutil.copytree(fixture, source)
        build = test["work"] / build_name
        bamboo_test.configure(source, build)
        bamboo_test.build(build)
        data = json.loads(bamboo_test.list_tests(build).stdout)
        if [entry["name"] for entry in data["tests"]] != ["consumer.existing", "consumer.package"]:
            raise AssertionError("Relocated consumer tests changed after loading Bamboo.")
        bamboo_test.ctest(build)


if __name__ == "__main__":
    main()
