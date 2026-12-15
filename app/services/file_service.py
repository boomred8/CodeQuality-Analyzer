from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from app.schemas.analysis import CodeAnalysisRequest


@contextmanager
def temporary_source_file(code: str) -> Iterator[Path]:
    """Create and automatically remove a temporary source file."""
    validated = CodeAnalysisRequest(code=code)

    with TemporaryDirectory(prefix="cqa_") as directory:
        file_path = Path(directory) / "source.py"

        file_path.write_bytes(
            validated.code.encode("utf-8")
        )
        yield file_path
