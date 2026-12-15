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
from app.services.normalizer import (
    normalize_bandit_severity,
)


logger = logging.getLogger(__name__)


class BanditAnalyzer(BaseAnalyzer):
    """Static security analysis using Bandit."""

    @property
    def name(self) -> AnalyzerName:
        return AnalyzerName.BANDIT

    def analyze(self, file_path: Path) -> AnalyzerResult:
        with TemporaryDirectory(
            prefix="cqa_bandit_"
        ) as directory:
            config_path = Path(directory) / "bandit.yaml"
            ini_path = Path(directory) / "bandit.ini"

            config_path.write_text(
                "{}\n",
                encoding="utf-8",
            )

            ini_path.write_text(
                "[bandit]\n",
                encoding="utf-8",
            )

            process = run_analyzer(
                analyzer=self.name,
                arguments=(
                    "--configfile",
                    str(config_path),
                    "--ini",
                    str(ini_path),
                    "--format",
                    "json",
                    "--ignore-nosec",
                    "--quiet",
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

        if process.failed or process.return_code not in {0, 1}:
            logger.warning("Bandit execution failed.")

            return AnalyzerResult(
                analyzer=self.name,
                status=AnalyzerStatus.FAILED,
                duration_ms=process.duration_ms,
                error="Analyzer execution failed.",
            )

        try:
            output = json.loads(process.stdout)

            if not isinstance(output, dict):
                raise ValueError("Invalid diagnostic format.")

            if output.get("errors"):
                raise ValueError(
                    "Bandit could not analyze the source."
                )

            diagnostics = output["results"]

            if not isinstance(diagnostics, list):
                raise ValueError("Invalid diagnostic format.")

            issues = [
                self._parse_issue(item, file_path.name)
                for item in diagnostics
            ]

        except (ValueError, TypeError, KeyError, AttributeError):
            logger.warning(
                "Failed to parse Bandit diagnostics."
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
        severity, category = normalize_bandit_severity(
            diagnostic["issue_severity"]
        )

        line = diagnostic.get("line_number")
        column = diagnostic.get("col_offset")

        return AnalysisIssue(
            analyzer=self.name,
            filename=filename,
            line=line if line and line > 0 else None,
            column=(
                column + 1
                if isinstance(column, int) and column >= 0
                else None
            ),
            rule_id=diagnostic["test_id"],
            severity=severity,
            category=category,
            message=diagnostic["issue_text"][:4000],
            recommendation=None,
        )
