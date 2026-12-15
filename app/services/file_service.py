import re

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from starlette.datastructures import UploadFile

from app.core.config import settings
from app.schemas.analysis import CodeAnalysisRequest


FILENAME_PATTERN = re.compile(
    r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,119}\.py",
    flags=re.ASCII | re.IGNORECASE,
)

ALLOWED_CONTENT_TYPES = frozenset({
    "text/x-python",
    "text/x-python-script",
    "application/x-python-code",
    "text/plain",
    "application/octet-stream",
})

READ_CHUNK_SIZE = 64 * 1024


class FileValidationError(Exception):
    """Raised when an uploaded file is invalid."""


class FileTooLargeError(FileValidationError):
    """Raised when a file exceeds the allowed size."""


def validate_filename(filename: str | None) -> str:
    """Validate the original filename."""

    if not filename:
        raise FileValidationError("Filename is required.")

    if not FILENAME_PATTERN.fullmatch(filename):
        raise FileValidationError(
            "Only valid Python filenames are allowed."
        )

    return filename


def validate_content_type(
    content_type: str | None,
) -> None:
    """Validate the declared file content type."""

    normalized_type = (
        (content_type or "")
        .split(";", 1)[0]
        .strip()
        .lower()
    )

    if normalized_type not in ALLOWED_CONTENT_TYPES:
        raise FileValidationError(
            "Unsupported file content type."
        )


async def read_uploaded_source(
    upload: UploadFile,
) -> str:
    """Read a Python file with bounded memory usage."""

    validate_filename(upload.filename)
    validate_content_type(upload.content_type)

    if (
        upload.size is not None
        and upload.size > settings.max_file_size
    ):
        raise FileTooLargeError(
            "File exceeds the allowed size."
        )

    content = bytearray()

    await upload.seek(0)

    while True:
        chunk = await upload.read(READ_CHUNK_SIZE)

        if not chunk:
            break

        if len(content) + len(chunk) > settings.max_file_size:
            raise FileTooLargeError(
                "File exceeds the allowed size."
            )

        content.extend(chunk)

    if not content:
        raise FileValidationError("File is empty.")

    if b"\x00" in content:
        raise FileValidationError(
            "Binary files are not allowed."
        )

    try:
        code = content.decode("utf-8-sig")

    except UnicodeDecodeError:
        raise FileValidationError(
            "File must use UTF-8 encoding."
        ) from None

    return code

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