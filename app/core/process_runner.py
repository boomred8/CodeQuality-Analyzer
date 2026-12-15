import os
import subprocess
import sys

from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from app.core.config import settings
from app.schemas.analysis import AnalyzerName


@dataclass(frozen=True, slots=True)
class ProcessResult:
    return_code: int | None
    stdout: str
    duration_ms: float
    timed_out: bool = False
    failed: bool = False

def build_environment() -> dict[str, str]:
    """Build a restricted environment for analyzer processes."""
    allowed_variables = (
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "TMPDIR",
    )
    environment = {
        key: os.environ[key]
        for key in allowed_variables
        if key in os.environ
    }

    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    return environment

def run_analyzer(
    analyzer: AnalyzerName,
    arguments: tuple[str, ...],
    working_directory: Path,
) -> ProcessResult:
    """Run an approved analyzer without using a shell."""
    if not isinstance(analyzer, AnalyzerName):
        raise ValueError("Unsupported analyzer.")

    command = [
        sys.executable,
        "-I",
        "-m",
        analyzer.value,
        *arguments,
    ]
    started_at = perf_counter()

    def elapsed_ms() -> float:
        return round(
            (perf_counter() - started_at) * 1000,
            2,
        )

    try:
        result = subprocess.run(
            command,
            cwd=working_directory,
            env=build_environment(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=settings.analyzer_timeout,
            shell=False,
            check=False,
            encoding="utf-8",
            errors="replace",
        )

        return ProcessResult(
            return_code=result.returncode,
            stdout=result.stdout,
            duration_ms=elapsed_ms(),
        )

    except subprocess.TimeoutExpired:
        return ProcessResult(
            return_code=None,
            stdout="",
            duration_ms=elapsed_ms(),
            timed_out=True,
        )

    except OSError:
        return ProcessResult(
            return_code=None,
            stdout="",
            duration_ms=elapsed_ms(),
            failed=True,
        )