import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_dashboard_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_activity_logs_page(client):
    response = client.get("/activity-logs/")
    assert response.status_code == 200


def test_file_monitoring_page(client):
    response = client.get("/file-monitoring/")
    assert response.status_code == 200


def test_scan_history_page(client):
    response = client.get("/scan-history/")
    assert response.status_code == 200


def test_reports_page(client):
    response = client.get("/reports/")
    assert response.status_code == 200


def test_settings_page(client):
    response = client.get("/settings/")
    assert response.status_code == 200


def test_security_headers(client):
    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "Content-Security-Policy" in response.headers


def test_session_cookie_security(client):
    response = client.get("/")

    cookie_headers = response.headers.getlist("Set-Cookie")

    assert any("HttpOnly" in cookie for cookie in cookie_headers)
    assert any("SameSite=Lax" in cookie for cookie in cookie_headers)


def test_csrf_protection(client):
    response = client.post("/scan-now")

    assert response.status_code == 400
