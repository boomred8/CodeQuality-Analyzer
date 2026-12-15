from enum import StrEnum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.core.source_validation import (
    validate_python_source,
)

from app.core.config import settings

class AnalyzerName(StrEnum):
    RUFF = "ruff"
    PYLINT = "pylint"
    MYPY = "mypy"
    BANDIT = "bandit"

class Severity(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"
    UNKNOWN = "unknown"

class IssueCategory(StrEnum):
    CODE_QUALITY = "code_quality"
    TYPE_CHECKING = "type_checking"
    SECURITY = "security"
    SYNTAX = "syntax"
    OTHER = "other"

class AnalyzerStatus(StrEnum):
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"

class StrictModel(BaseModel):
    """Base model with strict input validation."""
    model_config = ConfigDict(
        extra="forbid",
        hide_input_in_errors=True,
    )

class AnalysisOptions(StrictModel):
    """Common options for source code analysis."""
    analyzers: list[AnalyzerName] = Field(
        default_factory=lambda: list(AnalyzerName),
        min_length=1,
        max_length=len(AnalyzerName),
    )

    @field_validator("analyzers")
    @classmethod
    def validate_analyzers(
        cls,
        analyzers: list[AnalyzerName],
    ) -> list[AnalyzerName]:
        if len(analyzers) != len(set(analyzers)):
            raise ValueError(
                "Duplicate analyzers are not allowed."
            )
        return analyzers

class CodeAnalysisRequest(AnalysisOptions):
    """Request containing Python source code."""
    code: str = Field(
        strict=True,
        min_length=1,
        max_length=settings.max_code_length,
    )

    @field_validator("code")
    @classmethod
    def validate_code(cls, code: str) -> str:
        if not code.strip():
            raise ValueError("Source code cannot be empty.")

        if "\x00" in code:
            raise ValueError(
                "Null bytes are not allowed."
            )
        try:
            encoded_code = code.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError(
                "Invalid source code encoding."
            ) from None

        if len(encoded_code) > settings.max_file_size:
            raise ValueError(
                "Source code exceeds the allowed byte limit."
            )
        validate_python_source(code)
        return code

class AnalysisIssue(StrictModel):
    """Normalized diagnostic from a static analyzer."""
    analyzer: AnalyzerName

    filename: str = Field(
        min_length=1,
        max_length=255,
    )

    line: int | None = Field(
        default=None,
        ge=1,
    )

    column: int | None = Field(
        default=None,
        ge=1,
    )

    rule_id: str = Field(
        min_length=1,
        max_length=100,
    )

    severity: Severity
    category: IssueCategory

    message: str = Field(
        min_length=1,
        max_length=4000,
    )

    recommendation: str | None = Field(
        default=None,
        max_length=4000,
    )

class AnalyzerResult(StrictModel):
    """Result of an individual analyzer."""
    analyzer: AnalyzerName
    status: AnalyzerStatus

    duration_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
    )

    issues: list[AnalysisIssue] = Field(
        default_factory=list,
    )

    error: str | None = Field(
        default=None,
        max_length=500,
    )

class AnalysisSummary(StrictModel):
    """Aggregated analysis statistics."""
    total_issues: int = Field(default=0, ge=0)
    high: int = Field(default=0, ge=0)
    medium: int = Field(default=0, ge=0)
    low: int = Field(default=0, ge=0)
    info: int = Field(default=0, ge=0)
    unknown: int = Field(default=0, ge=0)

    successful_analyzers: int = Field(default=0, ge=0)
    failed_analyzers: int = Field(default=0, ge=0)
    timed_out_analyzers: int = Field(default=0, ge=0)

class AnalysisResponse(StrictModel):
    """Complete response returned by the analysis API."""
    filename: str = Field(
        min_length=1,
        max_length=255,
    )

    duration_ms: float = Field(
        ge=0,
        allow_inf_nan=False,
    )
    summary: AnalysisSummary

    results: list[AnalyzerResult] = Field(
        min_length=1,
        max_length=len(AnalyzerName),
    )
