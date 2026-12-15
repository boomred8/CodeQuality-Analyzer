from app.schemas.analysis import (
    IssueCategory,
    Severity,
)


def normalize_ruff_rule(
    rule_id: str,
) -> tuple[Severity, IssueCategory]:
    """Map Ruff rules to internal diagnostic categories."""
    if rule_id in {"E999", "invalid-syntax"}:
        return Severity.MEDIUM, IssueCategory.SYNTAX

    if rule_id.startswith("S"):
        return Severity.UNKNOWN, IssueCategory.SECURITY

    if rule_id in {"F821", "F823"}:
        return Severity.MEDIUM, IssueCategory.CODE_QUALITY

    if rule_id.startswith(("E", "W", "F", "I", "B")):
        return Severity.LOW, IssueCategory.CODE_QUALITY

    return Severity.UNKNOWN, IssueCategory.OTHER
