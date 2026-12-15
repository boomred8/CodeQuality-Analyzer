from fastapi import HTTPException, status

from app.schemas.analysis import (
    AnalysisResponse,
    CodeAnalysisRequest,
)

from app.services.analysis_service import (
    AnalysisBusyError,
    analysis_service,
)

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter(
    prefix="/api",
    tags=["Analysis"],
)

class HealthResponse(BaseModel):
    status: Literal["ok"]

class AnalyzerInfo(BaseModel):
    name: str
    description: str
    category: str
    implemented: bool

@router.get(
    "/health",
    response_model=HealthResponse,
)
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok")

@router.get(
    "/analyzers",
    response_model=list[AnalyzerInfo],
)
async def get_analyzers() -> list[AnalyzerInfo]:
    return [
        AnalyzerInfo(
            name="ruff",
            description="Python linting and code quality",
            category="code_quality",
            implemented=True,
        ),
        AnalyzerInfo(
            name="pylint",
            description="Python code structure and quality",
            category="code_quality",
            implemented=True,
        ),
        AnalyzerInfo(
            name="mypy",
            description="Static type checking",
            category="type_checking",
            implemented=True,
        ),
        AnalyzerInfo(
            name="bandit",
            description="Static security analysis",
            category="security",
            implemented=True,
        ),
    ]

@router.post(
    "/analyze/code",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    responses={
        403: {"description": "Forbidden origin"},
        413: {"description": "Request too large"},
        415: {"description": "Unsupported media type"},
        422: {"description": "Validation error"},
        429: {"description": "Rate limit exceeded"},
        503: {"description": "Analysis capacity exhausted"},
    },
)
def analyze_code(
    request: CodeAnalysisRequest,
) -> AnalysisResponse:

    try:
        return analysis_service.analyze(request)

    except AnalysisBusyError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Analysis service is busy. Try again later.",
            headers={"Retry-After": "5"},
        ) from None
