import bamboo_test
import registration_support
import targets_support


def declaration(name, scope="BOTH", types=None, conflicts=(), apply="_apply", validate=None):
    return registration_support.declaration(name, scope, types, conflicts, apply, validate)


def events(build):
    path = build / "events.log"
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def project(name, body, children=None, languages="NONE"):
    return targets_support.project(name, body, children, languages)


def configure(name, body, expected_events=(), children=None, languages="NONE"):
    source, build = project(name, body, children, languages)
    bamboo_test.configure(source, build, compiler=languages != "NONE")
    actual = events(build)
    if actual != list(expected_events):
        raise AssertionError(f"Callback events for {name}: expected {list(expected_events)!r}, got {actual!r}.")
    return source, build


def reject(name, body, expected, expected_events=(), children=None, languages="NONE"):
    test = bamboo_test.context()
    source, build = project(name, body, children, languages)
    command = [test["cmake"], "-S", source, "-B", build, "-G", test["generator"]]
    if test["platform"]:
        command.extend(["-A", test["platform"]])
    bamboo_test.expect_failure(f"Reject feature callback case {name}", command, expected)
    actual = events(build)
    if actual != list(expected_events):
        raise AssertionError(f"Callback events for rejected {name}: expected {list(expected_events)!r}, got {actual!r}.")
    return source, build
