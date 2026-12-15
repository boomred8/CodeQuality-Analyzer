"""Tests for Python source validation."""

import pytest

from app.core.source_validation import (
    InvalidPythonSourceError,
    validate_python_source,
)


@pytest.mark.parametrize(
    "source",
    [
        "print('Hello world')",
        "x = 10",
        "import os",
        "def calculate():\n    return 42",
        "password = 'test_password'",
        "eval('2 + 2')",
        "# Python comment",
    ],
)
def test_valid_python(source: str) -> None:
    validate_python_source(source)


@pytest.mark.parametrize(
    "source",
    [
        "const x = 10;",
        "let value = 42;",
        "function test() { return 1; }",
        "console.log('Hello');\nconst x = 1;",
        "<html><body>Hello</body></html>",
        "SELECT * FROM users;",
        "def broken(",
        "print('Hello'",
        "x = \x00",
    ],
)
def test_invalid_python(source: str) -> None:
    with pytest.raises(InvalidPythonSourceError):
        validate_python_source(source)


def test_source_is_not_executed(tmp_path) -> None:
    target = tmp_path / "execution_marker.txt"

    source = (
        "from pathlib import Path\n"
        f"Path({str(target)!r}).write_text('executed')"
    )

    validate_python_source(source)

    assert not target.exists()