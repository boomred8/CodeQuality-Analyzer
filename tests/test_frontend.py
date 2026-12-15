import pytest

from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    with TestClient(
        create_app(),
        base_url="http://localhost",
    ) as test_client:
        yield test_client


@pytest.mark.parametrize(
    "path",
    [
        "/static/css/style.css",
        "/static/js/main.js",
        "/static/js/api.js",
        "/static/js/i18n.js",
    ],
)
def test_static_assets(client, path: str) -> None:
    response = client.get(path)

    assert response.status_code == 200
    assert response.content


def test_frontend_content_security_policy(client) -> None:
    response = client.get("/")

    policy = response.headers["content-security-policy"]

    assert "script-src 'self'" in policy
    assert "object-src 'none'" in policy
    assert "frame-ancestors 'none'" in policy

    assert "'unsafe-inline'" not in policy
    assert "'unsafe-eval'" not in policy


def test_frontend_cache_control(client) -> None:
    response = client.get("/")

    assert response.headers["cache-control"] == "no-store"


def test_static_path_traversal(client) -> None:
    response = client.get(
        "/static/%2e%2e/%2e%2e/.env"
    )

    assert response.status_code == 404


def test_env_not_public(client) -> None:
    response = client.get("/.env")

    assert response.status_code == 404


def test_frontend_language_controls(client) -> None:
    response = client.get("/")

    assert 'data-lang="en"' in response.text
    assert 'data-lang="ru"' in response.text


def test_frontend_no_external_scripts(client) -> None:
    response = client.get("/")

    assert '<script src="https://' not in response.text
    assert '<script type="module" src="https://' not in response.text