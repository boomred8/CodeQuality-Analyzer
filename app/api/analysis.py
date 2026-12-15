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
            implemented=False,
        ),
        AnalyzerInfo(
            name="pylint",
            description="Python code structure and quality",
            category="code_quality",
            implemented=False,
        ),
        AnalyzerInfo(
            name="mypy",
            description="Static type checking",
            category="type_checking",
            implemented=False,
        ),
        AnalyzerInfo(
            name="bandit",
            description="Static security analysis",
            category="security",
            implemented=False,
        ),
    ]