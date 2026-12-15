from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.rate_limiter import RateLimiter
from app.main import create_app


def create_client() -> TestClient:
    return TestClient(
        create_app(),
        base_url="http://localhost",
    )


def test_analyze_code_endpoint() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={
                "code": "import os\n",
                "analyzers": ["ruff"],
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["summary"]["total_issues"] > 0

    assert data["results"][0]["analyzer"] == "ruff"


def test_invalid_analyzer() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={
                "code": "x = 1",
                "analyzers": ["powershell"],
            },
        )

    assert response.status_code == 422


def test_request_body_limit() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            content=b"x" * (
                settings.max_request_size + 1
            ),
            headers={
                "Content-Type": "application/json",
            },
        )

    assert response.status_code == 413


def test_streamed_request_body_limit() -> None:

    def chunks():
        remaining = settings.max_request_size + 1

        while remaining:
            size = min(65536, remaining)
            yield b"x" * size
            remaining -= size

    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            content=chunks(),
            headers={
                "Content-Type": "application/json",
            },
        )

    assert response.status_code == 413


def test_invalid_content_type() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            content="print('Hello')",
            headers={
                "Content-Type": "text/plain",
            },
        )

    assert response.status_code == 415


def test_untrusted_origin() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={"code": "x = 1"},
            headers={
                "Origin": "https://evil.example",
            },
        )

    assert response.status_code == 403


def test_cross_site_request() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={"code": "x = 1"},
            headers={
                "Sec-Fetch-Site": "cross-site",
            },
        )

    assert response.status_code == 403


def test_rate_limiter() -> None:
    limiter = RateLimiter(
        max_requests=2,
        window_seconds=60,
    )

    assert limiter.allow("127.0.0.1")
    assert limiter.allow("127.0.0.1")

    assert not limiter.allow("127.0.0.1")


def test_rate_limiter_independent_clients() -> None:
    limiter = RateLimiter(
        max_requests=1,
        window_seconds=60,
    )

    assert limiter.allow("client-a")
    assert not limiter.allow("client-a")

    assert limiter.allow("client-b")


def test_rate_limit_endpoint() -> None:
    with create_client() as client:

        for _ in range(settings.rate_limit_requests):

            response = client.post(
                "/api/analyze/code",
                json={"code": ""},
            )

            assert response.status_code == 422

        response = client.post(
            "/api/analyze/code",
            json={"code": ""},
        )

    assert response.status_code == 429

    assert "retry-after" in response.headers


def test_sensitive_input_not_exposed() -> None:
    secret = "secret-test-password"

    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={
                "code": "x = 1",
                "unexpected": secret,
            },
        )

    assert response.status_code == 422
    assert secret not in response.text


def test_rejected_request_security_headers() -> None:
    with create_client() as client:

        response = client.post(
            "/api/analyze/code",
            json={"code": "x = 1"},
            headers={
                "Origin": "https://evil.example",
            },
        )

    assert response.status_code == 403

    assert response.headers["x-frame-options"] == "DENY"

    assert response.headers["cache-control"] == "no-store"
