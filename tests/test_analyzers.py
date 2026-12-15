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


def test_ruff_syntax_error() -> None:
    code = "def broken_function(\n"

    with temporary_source_file(code) as file_path:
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
