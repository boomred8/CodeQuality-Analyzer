import pytest

from app.analyzers.pylint_analyzer import PylintAnalyzer
from app.analyzers.mypy_analyzer import MypyAnalyzer
from app.analyzers.bandit_analyzer import BanditAnalyzer
from app.schemas.analysis import IssueCategory

from pathlib import Path

from app.analyzers.ruff_analyzer import RuffAnalyzer
from app.core.process_runner import ProcessResult
from app.schemas.analysis import (
    AnalyzerName,
    AnalyzerStatus,
)
from app.services.file_service import temporary_source_file


def test_ruff_clean_code() -> None:
    code = "print('Hello World')\n"

    with temporary_source_file(code) as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert result.issues == []


def test_ruff_unused_import() -> None:
    code = "import os\n"

    with temporary_source_file(code) as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "F401"
        for issue in result.issues
    )


def test_ruff_undefined_variable() -> None:
    code = "print(undefined_variable)\n"

    with temporary_source_file(code) as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "F821"
        for issue in result.issues
    )


def test_ruff_syntax_error(tmp_path: Path) -> None:
    file_path = tmp_path / "source.py"

    file_path.write_text(
        "def broken_function(\n",
        encoding="utf-8",
    )

    result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert len(result.issues) > 0


def test_temporary_file_cleanup() -> None:
    with temporary_source_file("x = 1") as file_path:
        assert file_path.exists()

        directory = file_path.parent

    assert not file_path.exists()
    assert not directory.exists()


def test_temporary_files_are_isolated() -> None:
    with temporary_source_file("x = 1") as first:
        with temporary_source_file("x = 2") as second:
            assert first != second

            assert first.read_text(
                encoding="utf-8"
            ) == "x = 1"

            assert second.read_text(
                encoding="utf-8"
            ) == "x = 2"


def test_ruff_does_not_execute_code(tmp_path: Path) -> None:
    marker = tmp_path / "executed.txt"

    code = (
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).touch()\n"
    )

    with temporary_source_file(code) as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert not marker.exists()


def test_ruff_ignores_noqa() -> None:
    code = "import os  # noqa: F401\n"

    with temporary_source_file(code) as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "F401"
        for issue in result.issues
    )


def test_ruff_timeout(monkeypatch) -> None:
    def fake_runner(**kwargs):
        return ProcessResult(
            return_code=None,
            stdout="",
            duration_ms=30000,
            timed_out=True,
        )

    monkeypatch.setattr(
        "app.analyzers.ruff_analyzer.run_analyzer",
        fake_runner,
    )

    with temporary_source_file("x = 1") as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.TIMEOUT
    assert result.issues == []


def test_ruff_invalid_output(monkeypatch) -> None:
    def fake_runner(**kwargs):
        return ProcessResult(
            return_code=0,
            stdout="invalid json",
            duration_ms=10,
        )

    monkeypatch.setattr(
        "app.analyzers.ruff_analyzer.run_analyzer",
        fake_runner,
    )

    with temporary_source_file("x = 1") as file_path:
        result = RuffAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.FAILED


def test_ruff_analyzer_name() -> None:
    assert RuffAnalyzer().name == AnalyzerName.RUFF

def test_pylint_unused_import() -> None:
    with temporary_source_file(
        "import os\n"
    ) as file_path:
        result = PylintAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "W0611"
        for issue in result.issues
    )


def test_pylint_undefined_variable() -> None:
    with temporary_source_file(
        "print(undefined_variable)\n"
    ) as file_path:
        result = PylintAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "E0602"
        for issue in result.issues
    )


def test_mypy_clean_code() -> None:
    code = (
        "def add(a: int, b: int) -> int:\n"
        "    return a + b\n"
    )

    with temporary_source_file(code) as file_path:
        result = MypyAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert result.issues == []


def test_mypy_invalid_argument_type() -> None:
    code = (
        "def add(a: int, b: int) -> int:\n"
        "    return a + b\n\n"
        "add(1, '2')\n"
    )

    with temporary_source_file(code) as file_path:
        result = MypyAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "arg-type"
        for issue in result.issues
    )


def test_mypy_invalid_assignment() -> None:
    code = "number: int = 'hello'\n"

    with temporary_source_file(code) as file_path:
        result = MypyAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "assignment"
        for issue in result.issues
    )


def test_bandit_clean_code() -> None:
    with temporary_source_file(
        "print('Hello World')\n"
    ) as file_path:
        result = BanditAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert result.issues == []


def test_bandit_hardcoded_password() -> None:
    code = 'password = "admin123"\n'

    with temporary_source_file(code) as file_path:
        result = BanditAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "B105"
        for issue in result.issues
    )


def test_bandit_eval() -> None:
    code = 'eval("2 + 2")\n'

    with temporary_source_file(code) as file_path:
        result = BanditAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "B307"
        for issue in result.issues
    )


def test_bandit_security_category() -> None:
    code = 'password = "admin123"\n'

    with temporary_source_file(code) as file_path:
        result = BanditAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert result.issues

    assert all(
        issue.category == IssueCategory.SECURITY
        for issue in result.issues
    )


def test_bandit_ignores_nosec() -> None:
    code = 'password = "admin123"  # nosec\n'

    with temporary_source_file(code) as file_path:
        result = BanditAnalyzer().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS

    assert any(
        issue.rule_id == "B105"
        for issue in result.issues
    )


@pytest.mark.parametrize(
    "analyzer_class",
    [
        PylintAnalyzer,
        MypyAnalyzer,
        BanditAnalyzer,
    ],
)
def test_analyzers_do_not_execute_code(
    analyzer_class,
    tmp_path: Path,
) -> None:
    marker = tmp_path / "executed.txt"

    code = (
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).touch()\n"
    )

    with temporary_source_file(code) as file_path:
        result = analyzer_class().analyze(file_path)

    assert result.status == AnalyzerStatus.SUCCESS
    assert not marker.exists()


@pytest.mark.parametrize(
    ("analyzer_class", "module_name"),
    [
        (PylintAnalyzer, "pylint_analyzer"),
        (MypyAnalyzer, "mypy_analyzer"),
        (BanditAnalyzer, "bandit_analyzer"),
    ],
)
def test_analyzer_timeout(
    analyzer_class,
    module_name: str,
    monkeypatch,
) -> None:
    def fake_runner(**kwargs):
        return ProcessResult(
            return_code=None,
            stdout="",
            duration_ms=30000,
            timed_out=True,
        )

    monkeypatch.setattr(
        f"app.analyzers.{module_name}.run_analyzer",
        fake_runner,
    )

    with temporary_source_file("x = 1") as file_path:
        result = analyzer_class().analyze(file_path)

    assert result.status == AnalyzerStatus.TIMEOUT
    assert result.issues == []


@pytest.mark.parametrize(
    ("analyzer_class", "module_name"),
    [
        (PylintAnalyzer, "pylint_analyzer"),
        (MypyAnalyzer, "mypy_analyzer"),
        (BanditAnalyzer, "bandit_analyzer"),
    ],
)
def test_analyzer_invalid_output(
    analyzer_class,
    module_name: str,
    monkeypatch,
) -> None:
    def fake_runner(**kwargs):
        return ProcessResult(
            return_code=0,
            stdout="invalid json",
            duration_ms=10,
        )

    monkeypatch.setattr(
        f"app.analyzers.{module_name}.run_analyzer",
        fake_runner,
    )

    with temporary_source_file("x = 1") as file_path:
        result = analyzer_class().analyze(file_path)

    assert result.status == AnalyzerStatus.FAILED
