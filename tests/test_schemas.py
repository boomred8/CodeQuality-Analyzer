import pytest
from pydantic import ValidationError

from app.core.config import settings
from app.schemas.analysis import (
    AnalyzerName,
    CodeAnalysisRequest,
)


def test_valid_code() -> None:
    request = CodeAnalysisRequest(
        code="print('Hello World')",
        analyzers=["ruff", "bandit"],
    )

    assert request.code == "print('Hello World')"
    assert request.analyzers == [
        AnalyzerName.RUFF,
        AnalyzerName.BANDIT,
    ]

def test_default_analyzers() -> None:
    request = CodeAnalysisRequest(
        code="print('Hello')",
    )
    assert set(request.analyzers) == set(AnalyzerName)

@pytest.mark.parametrize(
    "code",
    [
        "",
        " ",
        "\n\n",
        "\t",
        "print('Hello')\x00",
        "\ud800",
        123,
        None,
        [],
    ],
)
def test_invalid_code(code: object) -> None:
    with pytest.raises(ValidationError):
        CodeAnalysisRequest.model_validate(
            {"code": code}
        )

def test_code_length_limit() -> None:
    code = "a" * (settings.max_code_length + 1)

    with pytest.raises(ValidationError):
        CodeAnalysisRequest(code=code)

def test_code_is_not_modified() -> None:
    code = "\ndef hello():\n    print('Hello')  \n\n"

    request = CodeAnalysisRequest(code=code)

    assert request.code == code

@pytest.mark.parametrize(
    "analyzers",
    [
        [],
        ["unknown"],
        ["cmd.exe"],
        ["powershell"],
        ["ruff", "ruff"],
        ["ruff", "bandit", "mypy", "pylint", "ruff"],
        "ruff",
        None,
    ],
)
def test_invalid_analyzers(analyzers: object) -> None:
    with pytest.raises(ValidationError):
        CodeAnalysisRequest.model_validate(
            {
                "code": "print('Hello')",
                "analyzers": analyzers,
            }
        )


def test_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        CodeAnalysisRequest.model_validate(
            {
                "code": "print('Hello')",
                "is_admin": True,
            }
        )

def test_independent_default_lists() -> None:
    first = CodeAnalysisRequest(code="x = 1")
    second = CodeAnalysisRequest(code="x = 2")

    first.analyzers.clear()

    assert len(second.analyzers) == 4

def test_security_related_code_is_accepted() -> None:
    code = "import os\nos.system('echo test')"

    request = CodeAnalysisRequest(code=code)
    assert request.code == code
