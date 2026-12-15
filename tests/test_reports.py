import sqlite3

import pytest

from app import create_app


@pytest.fixture
def reports_client(tmp_path, monkeypatch):
    database_path = tmp_path / "test_reports.db"

    def get_test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    connection = get_test_connection()

    try:
        connection.executescript("""
            CREATE TABLE file_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL UNIQUE,
                file_hash TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                last_status TEXT NOT NULL,
                last_scanned TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_files INTEGER NOT NULL,
                new_files INTEGER NOT NULL,
                modified_files INTEGER NOT NULL,
                deleted_files INTEGER NOT NULL,
                unchanged_files INTEGER NOT NULL
            );

            CREATE TABLE activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        connection.commit()

    finally:
        connection.close()

    monkeypatch.setattr(
        "app.routes.reports.get_connection",
        get_test_connection
    )

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client

    if database_path.exists():
        database_path.unlink()


def insert_test_data(get_connection):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO file_records
            (file_path, file_hash, file_size, last_status)
            VALUES (?, ?, ?, ?)
        """, ("test.txt", "abc123", 100, "NEW"))

        connection.execute("""
            INSERT INTO scan_history
            (total_files, new_files, modified_files,
             deleted_files, unchanged_files)
            VALUES (1, 1, 0, 0, 0)
        """)

        connection.execute("""
            INSERT INTO activity_logs
            (file_path, event_type)
            VALUES (?, ?)
        """, ("test.txt", "NEW"))

        connection.commit()

    finally:
        connection.close()


def test_reports_dashboard(reports_client):
    response = reports_client.get("/reports/")

    assert response.status_code == 200
    assert b"GUJJU CYBERX" in response.data


def test_csv_export_empty_database(reports_client):
    response = reports_client.get("/reports/export/csv")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert "attachment" in response.headers["Content-Disposition"]

    content = response.data.decode("utf-8-sig")

    assert "No scan history available" in content


def test_csv_export_with_data(reports_client):
    from app.routes.reports import get_connection

    insert_test_data(get_connection)

    response = reports_client.get("/reports/export/csv")

    assert response.status_code == 200

    content = response.data.decode("utf-8-sig")

    assert "test.txt" in content
    assert "abc123" in content
    assert "LATEST SCAN SUMMARY" in content
    assert "RECENT SECURITY EVENTS" in content


def test_pdf_export_empty_database(reports_client):
    response = reports_client.get("/reports/export/pdf")

    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.data.startswith(b"%PDF")


def test_pdf_export_with_data(reports_client):
    from app.routes.reports import get_connection

    insert_test_data(get_connection)

    response = reports_client.get("/reports/export/pdf")

    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.data.startswith(b"%PDF")
