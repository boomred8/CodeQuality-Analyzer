import pytest

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import create_app

from app.services.file_service import (
    FileValidationError,
    validate_filename,
)


@pytest.fixture
def client():
    with TestClient(
        create_app(),
        base_url="http://localhost",
    ) as test_client:
        yield test_client


def test_valid_file_upload(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"import os\n",
                "text/x-python",
            ),
        },
        data={"analyzers": "ruff"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "example.py"
    assert len(data["results"]) == 1
    assert data["results"][0]["status"] == "success"

    assert any(
        issue["rule_id"] == "F401"
        for issue in data["results"][0]["issues"]
    )


def test_default_analyzers(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"print('Hello')\n",
                "text/plain",
            ),
        },
    )

    assert response.status_code == 200
    assert len(response.json()["results"]) == 4


def test_multiple_analyzers(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"import os\n",
                "text/plain",
            ),
        },
        data={"analyzers": ["ruff", "bandit"]},
    )

    assert response.status_code == 200

    names = {
        result["analyzer"]
        for result in response.json()["results"]
    }

    assert names == {"ruff", "bandit"}


@pytest.mark.parametrize(
    "filename",
    [
        "script.exe",
        "script.php",
        "script.py.exe",
        "script.exe.py",
        "../../script.py",
        "..\\script.py",
        "folder/script.py",
        "script.zip",
        ".py",
        "",
        "a" * 200 + ".py",
    ],
)
def test_invalid_filename(filename: str) -> None:
    with pytest.raises(FileValidationError):
        validate_filename(filename)


def test_invalid_extension(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "script.exe",
                b"print('Hello')",
                "application/octet-stream",
            ),
        },
    )

    assert response.status_code == 422


def test_empty_file(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "empty.py",
                b"",
                "text/plain",
            ),
        },
    )

    assert response.status_code == 422


def test_binary_file(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "binary.py",
                b"\x00\x01\x02\x03",
                "application/octet-stream",
            ),
        },
    )

    assert response.status_code == 422


def test_invalid_encoding(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "invalid.py",
                b"\xff\xfe\xff",
                "text/plain",
            ),
        },
    )

    assert response.status_code == 422


def test_file_size_limit(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "large.py",
                b"a" * (settings.max_file_size + 1),
                "text/plain",
            ),
        },
    )

    assert response.status_code == 413


def test_invalid_mime_type(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"print('Hello')",
                "image/png",
            ),
        },
    )

    assert response.status_code == 422


def test_invalid_analyzer(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"x = 1",
                "text/plain",
            ),
        },
        data={"analyzers": "cmd.exe"},
    )

    assert response.status_code == 422


def test_duplicate_analyzers(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"x = 1",
                "text/plain",
            ),
        },
        data={"analyzers": ["ruff", "ruff"]},
    )

    assert response.status_code == 422


def test_multiple_files_rejected(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files=[
            (
                "file",
                ("first.py", b"x = 1", "text/plain"),
            ),
            (
                "file",
                ("second.py", b"x = 2", "text/plain"),
            ),
        ],
    )

    assert response.status_code == 400


def test_unknown_form_field(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"x = 1",
                "text/plain",
            ),
        },
        data={"is_admin": "true"},
    )

    assert response.status_code == 422


def test_too_many_form_fields(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"x = 1",
                "text/plain",
            ),
        },
        data={
            "analyzers": [
                "ruff",
                "pylint",
                "mypy",
                "bandit",
                "ruff",
            ],
        },
    )

    assert response.status_code == 400


def test_file_upload_cross_site(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                b"x = 1",
                "text/plain",
            ),
        },
        headers={
            "Origin": "https://evil.example",
        },
    )

    assert response.status_code == 403


def test_file_upload_wrong_content_type(client) -> None:
    response = client.post(
        "/api/analyze/file",
        json={"code": "x = 1"},
    )

    assert response.status_code == 415


def test_unsupported_content_encoding(client) -> None:
    response = client.post(
        "/api/analyze/code",
        json={"code": "x = 1"},
        headers={"Content-Encoding": "gzip"},
    )

    assert response.status_code == 415


def test_uploaded_code_is_not_executed(
    client,
    tmp_path,
) -> None:
    marker = tmp_path / "executed.txt"

    code = (
        "from pathlib import Path\n"
        f"Path({str(marker)!r}).touch()\n"
    )

    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "example.py",
                code.encode("utf-8"),
                "text/plain",
            ),
        },
    )

    assert response.status_code == 200

    assert all(
        result["status"] == "success"
        for result in response.json()["results"]
    )

    assert not marker.exists()


def test_original_filename_in_diagnostics(client) -> None:
    response = client.post(
        "/api/analyze/file",
        files={
            "file": (
                "original.py",
                b"import os\n",
                "text/plain",
            ),
        },
        data={"analyzers": "ruff"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "original.py"

    for result in data["results"]:
        for issue in result["issues"]:
            assert issue["filename"] == "original.py"
