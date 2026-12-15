from abc import ABC, abstractmethod
from pathlib import Path

from app.schemas.analysis import (
    AnalyzerName,
    AnalyzerResult,
)


class BaseAnalyzer(ABC):
    """Common interface for static analysis tools."""
    @property
    @abstractmethod
    def name(self) -> AnalyzerName:
        """Return the analyzer name."""
        raise NotImplementedError

    @abstractmethod
    def analyze(self, file_path: Path) -> AnalyzerResult:
        """Analyze a Python source file."""
        raise NotImplementedError
