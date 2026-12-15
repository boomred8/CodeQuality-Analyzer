import json
import logging

from pathlib import Path

from app.analyzers.base import BaseAnalyzer
from app.core.process_runner import run_analyzer
from app.schemas.analysis import (
    AnalysisIssue,
    AnalyzerName,
    AnalyzerResult,
    AnalyzerStatus,
)
from app.services.normalizer import normalize_ruff_rule


logger = logging.getLogger(__name__)

class RuffAnalyzer(BaseAnalyzer):
    """Static Python code analysis using Ruff."""
    @property
    def name(self) -> AnalyzerName:
        return AnalyzerName.RUFF

    def analyze(self, file_path: Path) -> AnalyzerResult:
        process = run_analyzer(
            analyzer=self.name,
            arguments=(
                "check",
                "--isolated",
                "--no-cache",
                "--output-format",
                "json",
                "--select",
                "E,F,W,I,B",
                "--ignore-noqa",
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
            logger.warning("Ruff execution failed.")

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
            logger.warning("Failed to parse Ruff diagnostics.")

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
        rule_id = diagnostic.get("code") or "invalid-syntax"

        severity, category = normalize_ruff_rule(rule_id)

        location = diagnostic.get("location") or {}
        fix = diagnostic.get("fix") or {}

        recommendation = fix.get("message")

        return AnalysisIssue(
            analyzer=self.name,
            filename=filename,
            line=location.get("row"),
            column=location.get("column"),
            rule_id=rule_id,
            severity=severity,
            category=category,
            message=diagnostic["message"][:4000],
            recommendation=(
                recommendation[:4000]
                if recommendation
                else None
            ),
        )
