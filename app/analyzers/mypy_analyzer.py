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
from app.services.normalizer import normalize_mypy_rule


logger = logging.getLogger(__name__)


class MypyAnalyzer(BaseAnalyzer):
    """Static type checking using mypy."""

    @property
    def name(self) -> AnalyzerName:
        return AnalyzerName.MYPY

    def analyze(self, file_path: Path) -> AnalyzerResult:
        with TemporaryDirectory(
            prefix="cqa_mypy_"
        ) as directory:
            config_path = Path(directory) / "mypy.ini"
            cache_path = Path(directory) / "cache"

            config_path.write_text(
                "[mypy]\n",
                encoding="utf-8",
            )

            process = run_analyzer(
                analyzer=self.name,
                arguments=(
                    "--config-file",
                    str(config_path),
                    "--output",
                    "json",
                    "--no-incremental",
                    "--cache-dir",
                    str(cache_path),
                    "--no-site-packages",
                    "--follow-imports=skip",
                    "--ignore-missing-imports",
                    "--check-untyped-defs",
                    "--show-error-codes",
                    "--warn-unused-ignores",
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

        if process.failed or process.return_code not in {0, 1, 2}:
            logger.warning("mypy execution failed.")

            return AnalyzerResult(
                analyzer=self.name,
                status=AnalyzerStatus.FAILED,
                duration_ms=process.duration_ms,
                error="Analyzer execution failed.",
            )

        try:
            issues = []

            for line in process.stdout.splitlines():
                if not line.strip():
                    continue

                diagnostic = json.loads(line)

                if not isinstance(diagnostic, dict):
                    raise ValueError(
                        "Invalid diagnostic format."
                    )

                issues.append(
                    self._parse_issue(
                        diagnostic,
                        file_path.name,
                    )
                )

            if process.return_code != 0 and not issues:
                raise ValueError(
                    "Missing diagnostic output."
                )

        except (ValueError, TypeError, KeyError, AttributeError):
            logger.warning(
                "Failed to parse mypy diagnostics."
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
        rule_id = diagnostic.get("code") or "unknown"

        severity, category = normalize_mypy_rule(
            message_type=diagnostic["severity"],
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
