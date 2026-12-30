import shutil

import bamboo_test


def main():
    test = bamboo_test.context()
    bamboo_test.make_archive()
    source = test["work"] / "consumer"
    shutil.copytree(test["source"] / "integration" / "package" / "consumer" / "before-project", source)
    build = test["work"] / "build"
    bamboo_test.configure(source, build)
    bamboo_test.build(build)
    bamboo_test.ctest(build)


if __name__ == "__main__":
    main()
