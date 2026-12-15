import pytest

from app.schemas.analysis import (
    AnalyzerName,
    AnalyzerStatus,
    CodeAnalysisRequest,
)

from app.services.analysis_service import (
    AnalysisBusyError,
    AnalysisService,
)


def test_single_analyzer() -> None:
    service = AnalysisService()

    request = CodeAnalysisRequest(
        code="import os\n",
        analyzers=[AnalyzerName.RUFF],
    )

    response = service.analyze(request)

    assert len(response.results) == 1

    assert response.results[0].analyzer == AnalyzerName.RUFF

    assert response.results[0].status == AnalyzerStatus.SUCCESS

    assert response.summary.successful_analyzers == 1

    assert response.summary.total_issues > 0


def test_all_analyzers() -> None:
    service = AnalysisService()

    request = CodeAnalysisRequest(
        code="print('Hello World')\n",
    )

    response = service.analyze(request)

    assert len(response.results) == 4
    assert response.summary.successful_analyzers == 4


def test_summary_consistency() -> None:
    service = AnalysisService()

    request = CodeAnalysisRequest(
        code='import os\npassword = "admin123"\n',
        analyzers=[
            AnalyzerName.RUFF,
            AnalyzerName.BANDIT,
        ],
    )

    response = service.analyze(request)

    summary = response.summary

    assert summary.total_issues == (
        summary.high
        + summary.medium
        + summary.low
        + summary.info
        + summary.unknown
    )

    assert summary.total_issues == sum(
        len(result.issues)
        for result in response.results
    )


def test_partial_analyzer_failure(monkeypatch) -> None:
    service = AnalysisService()

    def broken_analyzer(file_path):
        raise RuntimeError("Internal test error")

    monkeypatch.setattr(
        service._analyzers[AnalyzerName.RUFF],
        "analyze",
        broken_analyzer,
    )

    request = CodeAnalysisRequest(
        code='password = "admin123"\n',
        analyzers=[
            AnalyzerName.RUFF,
            AnalyzerName.BANDIT,
        ],
    )

    response = service.analyze(request)

    assert response.summary.failed_analyzers == 1
    assert response.summary.successful_analyzers == 1

    assert response.results[0].status == AnalyzerStatus.FAILED

    assert response.results[1].status == AnalyzerStatus.SUCCESS


def test_concurrency_limit() -> None:
    service = AnalysisService()

    request = CodeAnalysisRequest(
        code="x = 1",
        analyzers=[AnalyzerName.RUFF],
    )

    acquired = 0

    try:
        while service._semaphore.acquire(blocking=False):
            acquired += 1

        with pytest.raises(AnalysisBusyError):
            service.analyze(request)

    finally:
        for _ in range(acquired):
            service._semaphore.release()


def test_semaphore_released_after_analysis() -> None:
    service = AnalysisService()

    request = CodeAnalysisRequest(
        code="x = 1\n",
        analyzers=[AnalyzerName.RUFF],
    )

    first = service.analyze(request)
    second = service.analyze(request)

    assert first.summary.successful_analyzers == 1
    assert second.summary.successful_analyzers == 1
