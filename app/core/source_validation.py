"""Python source code validation."""
import ast


class InvalidPythonSourceError(ValueError):
    """Raised when source code cannot be parsed as Python."""

def validate_python_source(source: str) -> None:
    """Validate Python syntax without executing source code."""
    try:
        ast.parse(
            source,
            filename="source.py",
            mode="exec",
        )

    except (SyntaxError, ValueError, RecursionError):
        raise InvalidPythonSourceError(
            "Invalid Python source code."
        ) from None