import json
import sys

import bamboo_test


def main():
    test = bamboo_test.context()
    launcher = test["package"] / "scripts" / "MsvcRun.cmake"
    environment = test["work"] / "environment file.cmake"
    environment.write_text("set(ENV{BAMBOO_SETUP_TEST_VALUE} [==[refreshed]==])\n", encoding="utf-8")
    code = "import json,os,sys; print(json.dumps([os.getenv('BAMBOO_SETUP_TEST_VALUE'), sys.argv[1:]]))"
    command = [
        test["cmake"], f"-DBAMBOO_MSVC_ENVIRONMENT={environment}", "-P", launcher, "--",
        sys.executable, "-c", code, "argument with spaces", "semi;colon", "closing ]=] token",
    ]
    result = bamboo_test.run("Forward MSVC launcher arguments", command)
    payload = json.loads(result.stdout.strip().splitlines()[-1])
    expected = ["refreshed", ["argument with spaces", "semi;colon", "closing ]=] token"]]
    if payload != expected:
        raise AssertionError(f"MSVC launcher changed the environment or arguments: {payload!r}")
    bamboo_test.expect_failure(
        "Preserve MSVC launcher failures",
        [test["cmake"], f"-DBAMBOO_MSVC_ENVIRONMENT={environment}", "-P", launcher, "--", sys.executable, "-c", "raise SystemExit(37)"],
        "MSVC command failed: 37",
    )


if __name__ == "__main__":
    main()
