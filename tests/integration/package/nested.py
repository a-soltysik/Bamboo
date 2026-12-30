import shutil

import bamboo_test


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    fixture = test["source"] / "integration" / "package" / "consumer" / "nested"
    for order in ("parent-first", "child-first"):
        source = test["work"] / f"consumer-{order}"
        shutil.copytree(fixture, source)
        build = test["work"] / f"build-{order}"
        child_first = order == "child-first"
        bamboo_test.configure(source, build, [f"-DBAMBOO_CHILD_FIRST={'ON' if child_first else 'OFF'}"])
        bamboo_test.build(build)
        bamboo_test.ctest(build)


if __name__ == "__main__":
    main()
