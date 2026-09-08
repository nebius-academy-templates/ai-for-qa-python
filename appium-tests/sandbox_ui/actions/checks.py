"""Assertions with one failure-message format: `what ==> expected: <x> but was: <y>`."""


def assert_equals(expected: object, actual: object, what: str | None = None) -> None:
    prefix = f"{what} ==> " if what else ""
    assert actual == expected, f"{prefix}expected: <{expected}> but was: <{actual}>"


def assert_false(actual: bool, what: str) -> None:
    assert not actual, f"{what} ==> expected: <false> but was: <true>"


def assert_true(actual: bool, what: str) -> None:
    assert actual, f"{what} ==> expected: <true> but was: <false>"
