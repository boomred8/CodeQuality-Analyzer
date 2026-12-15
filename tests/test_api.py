from fastapi.testclient import TestClient

from app.main import app


client = TestClient(
    app,
    base_url="http://localhost",
)

def test_root_endpoint() -> None:
    response = client.get("/")

    assert response.status_code == 200

    assert "text/html" in response.headers["content-type"]

    assert "CodeQuality Analyzer" in response.text

    assert "/static/css/style.css" in response.text

    assert "/static/js/main.js" in response.text

def test_health_check() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_get_analyzers() -> None:
    response = client.get("/api/analyzers")
    assert response.status_code == 200

    names = {
        analyzer["name"]
        for analyzer in response.json()
    }

    assert names == {
        "ruff",
        "pylint",
        "mypy",
        "bandit",
    }

def test_security_headers() -> None:
    response = client.get("/api/health")

    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert "content-security-policy" in response.headers


def test_invalid_host_header() -> None:
    response = client.get(
        "/api/health",
        headers={"Host": "evil.example"},
    )
    assert response.status_code == 400

def test_unknown_endpoint() -> None:
    response = client.get("/api/unknown")
    assert response.status_code == 404

def test_invalid_http_method() -> None:
    response = client.post("/api/health")
    assert response.status_code == 405

def test_validation_error_does_not_expose_input() -> None:
    from fastapi import FastAPI

    from app.core.exceptions import (
        validation_exception_handler,
    )
    from app.schemas.analysis import CodeAnalysisRequest
    from fastapi.exceptions import RequestValidationError

    test_app = FastAPI()

    test_app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    @test_app.post("/validate")
    async def validate(request: CodeAnalysisRequest):
        return {"status": "ok"}

    test_client = TestClient(test_app)
    sensitive_value = "secret-test-password"

    response = test_client.post(
        "/validate",
        json={
            "code": "print('Hello')",
            "unexpected_field": sensitive_value,
        },
    )

    assert response.status_code == 422
    assert sensitive_value not in response.text

    assert response.json() == {
        "detail": "Request validation failed.",
        "error_code": "VALIDATION_ERROR",
    }

