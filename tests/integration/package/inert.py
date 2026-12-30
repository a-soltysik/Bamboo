import json
import shutil

import bamboo_test


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    source = test["work"] / "consumer"
    shutil.copytree(test["source"] / "integration" / "package" / "consumer" / "basic", source)
    for standard in (23, 20):
        lists = []
        for state, load in (("before", "OFF"), ("after", "ON")):
            build = test["work"] / f"build-{standard}-{state}"
            bamboo_test.configure(source, build, [f"-DBAMBOO_EXPECTED_STANDARD={standard}", f"-DBAMBOO_LOAD_PACKAGE={load}"])
            data = json.loads(bamboo_test.list_tests(build).stdout)
            names = [entry["name"] for entry in data["tests"]]
            if names != ["consumer.existing", "consumer.package"]:
                raise AssertionError(f"Consumer tests changed {state} Bamboo load: {names}")
            lists.append(names)
            bamboo_test.build(build)
            bamboo_test.ctest(build)
        if lists[0] != lists[1]:
            raise AssertionError("Loading Bamboo changed the consumer's test list.")


if __name__ == "__main__":
    main()
