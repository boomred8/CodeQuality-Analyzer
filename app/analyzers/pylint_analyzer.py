import json
import logging

from pathlib import Path
from tempfile import TemporaryDirectory

from app.analyzers.base import BaseAnalyzer
from app.core.process_runner import run_analyzer
from app.schemas.analysis import (
    AnalysisIssue,
    AnalyzerName,
    AnalyzerResult,
    AnalyzerStatus,
)
from app.services.normalizer import normalize_pylint_rule


logger = logging.getLogger(__name__)


class PylintAnalyzer(BaseAnalyzer):
    """Static Python code analysis using Pylint."""

    @property
    def name(self) -> AnalyzerName:
        return AnalyzerName.PYLINT

    def analyze(self, file_path: Path) -> AnalyzerResult:
        with TemporaryDirectory(
            prefix="cqa_pylint_"
        ) as directory:
            config_path = Path(directory) / "pylintrc"

            config_path.write_text(
                "[MAIN]\n",
                encoding="utf-8",
            )

            process = run_analyzer(
                analyzer=self.name,
                arguments=(
                    f"--rcfile={config_path}",
                    "--output-format=json",
                    "--reports=no",
                    "--score=no",
                    "--persistent=no",
                    "--jobs=1",
                    "--unsafe-load-any-extension=no",
                    "--load-plugins=",
                    "--init-hook=",
                    "--",
                    str(file_path.resolve()),
                ),
                working_directory=file_path.parent,
            )

        if process.timed_out:
            return AnalyzerResult(
                analyzer=self.name,
                status=AnalyzerStatus.TIMEOUT,
                duration_ms=process.duration_ms,
                error="Analyzer execution timed out.",
            )

        if (
            process.failed
            or process.return_code is None
            or not 0 <= process.return_code <= 63
            or process.return_code & 32
        ):
            logger.warning("Pylint execution failed.")

            return AnalyzerResult(
                analyzer=self.name,
                status=AnalyzerStatus.FAILED,
                duration_ms=process.duration_ms,
                error="Analyzer execution failed.",
            )

        try:
            diagnostics = json.loads(process.stdout)

            if not isinstance(diagnostics, list):
                raise ValueError("Invalid diagnostic format.")

            issues = [
                self._parse_issue(item, file_path.name)
                for item in diagnostics
            ]

        except (ValueError, TypeError, KeyError, AttributeError):
            logger.warning(
                "Failed to parse Pylint diagnostics."
            )

            return AnalyzerResult(
                analyzer=self.name,
                status=AnalyzerStatus.FAILED,
                duration_ms=process.duration_ms,
                error="Unable to process analyzer results.",
            )

        return AnalyzerResult(
            analyzer=self.name,
            status=AnalyzerStatus.SUCCESS,
            duration_ms=process.duration_ms,
            issues=issues,
        )

    def _parse_issue(
        self,
        diagnostic: dict,
        filename: str,
    ) -> AnalysisIssue:
        rule_id = diagnostic["message-id"]

        severity, category = normalize_pylint_rule(
            message_type=diagnostic["type"],
            rule_id=rule_id,
        )

        line = diagnostic.get("line")
        column = diagnostic.get("column")

        return AnalysisIssue(
            analyzer=self.name,
            filename=filename,
            line=line if line and line > 0 else None,
            column=(
                column + 1
                if isinstance(column, int) and column >= 0
                else None
            ),
            rule_id=rule_id,
            severity=severity,
            category=category,
            message=diagnostic["message"][:4000],
            recommendation=None,
        )
