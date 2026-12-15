from app.schemas.analysis import (
    IssueCategory,
    Severity,
)


def normalize_ruff_rule(
    rule_id: str,
) -> tuple[Severity, IssueCategory]:
    """Normalize Ruff diagnostics."""

    if rule_id in {"E999", "invalid-syntax"}:
        return Severity.MEDIUM, IssueCategory.SYNTAX

    if rule_id.startswith("S"):
        return Severity.UNKNOWN, IssueCategory.SECURITY

    if rule_id in {"F821", "F823"}:
        return Severity.MEDIUM, IssueCategory.CODE_QUALITY

    if rule_id.startswith(("E", "W", "F", "I", "B")):
        return Severity.LOW, IssueCategory.CODE_QUALITY

    return Severity.UNKNOWN, IssueCategory.OTHER


def normalize_pylint_rule(
    message_type: str,
    rule_id: str,
) -> tuple[Severity, IssueCategory]:
    """Normalize Pylint diagnostics."""

    severity_mapping = {
        "fatal": Severity.HIGH,
        "error": Severity.MEDIUM,
        "warning": Severity.MEDIUM,
        "refactor": Severity.LOW,
        "convention": Severity.LOW,
        "info": Severity.INFO,
    }

    severity = severity_mapping.get(
        message_type.lower(),
        Severity.UNKNOWN,
    )

    if rule_id == "E0001":
        return severity, IssueCategory.SYNTAX

    if rule_id in {"W0123", "W0122"}:
        return severity, IssueCategory.SECURITY

    return severity, IssueCategory.CODE_QUALITY


def normalize_mypy_rule(
    message_type: str,
    rule_id: str,
) -> tuple[Severity, IssueCategory]:
    """Normalize mypy diagnostics."""

    severity_mapping = {
        "error": Severity.MEDIUM,
        "warning": Severity.LOW,
        "note": Severity.INFO,
    }

    severity = severity_mapping.get(
        message_type.lower(),
        Severity.UNKNOWN,
    )

    if rule_id == "syntax":
        return severity, IssueCategory.SYNTAX

    return severity, IssueCategory.TYPE_CHECKING


def normalize_bandit_severity(
    severity: str,
) -> tuple[Severity, IssueCategory]:
    """Normalize Bandit security diagnostics."""

    severity_mapping = {
        "HIGH": Severity.HIGH,
        "MEDIUM": Severity.MEDIUM,
        "LOW": Severity.LOW,
    }

    return (
        severity_mapping.get(
            severity.upper(),
            Severity.UNKNOWN,
        ),
        IssueCategory.SECURITY,
    )
