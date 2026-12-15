import logging

from threading import BoundedSemaphore
from time import perf_counter

from app.analyzers.base import BaseAnalyzer
from app.analyzers.ruff_analyzer import RuffAnalyzer
from app.analyzers.pylint_analyzer import PylintAnalyzer
from app.analyzers.mypy_analyzer import MypyAnalyzer
from app.analyzers.bandit_analyzer import BanditAnalyzer

from app.core.config import settings

from app.schemas.analysis import (
    AnalyzerName,
    AnalyzerResult,
    AnalyzerStatus,
    AnalysisResponse,
    AnalysisSummary,
    CodeAnalysisRequest,
    Severity,
)

from app.services.file_service import temporary_source_file


logger = logging.getLogger(__name__)


class AnalysisBusyError(Exception):
    """Raised when the analysis capacity is exhausted."""


class AnalysisService:
    """Coordinate static analysis tools."""

    def __init__(self) -> None:
        self._analyzers: dict[AnalyzerName, BaseAnalyzer] = {
            AnalyzerName.RUFF: RuffAnalyzer(),
            AnalyzerName.PYLINT: PylintAnalyzer(),
            AnalyzerName.MYPY: MypyAnalyzer(),
            AnalyzerName.BANDIT: BanditAnalyzer(),
        }

        self._semaphore = BoundedSemaphore(
            settings.max_concurrent_scans
        )

    def analyze(
        self,
        request: CodeAnalysisRequest,
    ) -> AnalysisResponse:
        """Analyze validated Python source code."""

        acquired = self._semaphore.acquire(
            blocking=False
        )

        if not acquired:
            logger.warning("Analysis capacity exhausted.")
            raise AnalysisBusyError

        started_at = perf_counter()

        try:
            results: list[AnalyzerResult] = []

            with temporary_source_file(
                request.code
            ) as file_path:

                for analyzer_name in request.analyzers:
                    analyzer = self._analyzers[analyzer_name]

                    analyzer_started_at = perf_counter()

                    try:
                        result = analyzer.analyze(file_path)

                    except Exception as exc:
                        logger.error(
                            "Analyzer %s failed: %s",
                            analyzer_name.value,
                            type(exc).__name__,
                        )

                        result = AnalyzerResult(
                            analyzer=analyzer_name,
                            status=AnalyzerStatus.FAILED,
                            duration_ms=round(
                                (
                                    perf_counter()
                                    - analyzer_started_at
                                ) * 1000,
                                2,
                            ),
                            error="Analyzer execution failed.",
                        )

                    results.append(result)

            summary = self._build_summary(results)

            return AnalysisResponse(
                filename="source.py",
                duration_ms=round(
                    (perf_counter() - started_at) * 1000,
                    2,
                ),
                summary=summary,
                results=results,
            )

        finally:
            self._semaphore.release()

    @staticmethod
    def _build_summary(
        results: list[AnalyzerResult],
    ) -> AnalysisSummary:
        """Aggregate normalized analysis results."""

        summary = AnalysisSummary()

        for result in results:

            if result.status == AnalyzerStatus.SUCCESS:
                summary.successful_analyzers += 1

            elif result.status == AnalyzerStatus.FAILED:
                summary.failed_analyzers += 1

            elif result.status == AnalyzerStatus.TIMEOUT:
                summary.timed_out_analyzers += 1

            for issue in result.issues:
                summary.total_issues += 1

                match issue.severity:
                    case Severity.HIGH:
                        summary.high += 1

                    case Severity.MEDIUM:
                        summary.medium += 1

                    case Severity.LOW:
                        summary.low += 1

                    case Severity.INFO:
                        summary.info += 1

                    case Severity.UNKNOWN:
                        summary.unknown += 1

        return summary


analysis_service = AnalysisService()
