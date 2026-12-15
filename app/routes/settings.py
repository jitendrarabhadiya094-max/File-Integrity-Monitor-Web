from flask import Blueprint, render_template
from pathlib import Path
from app.database.db import get_connection


settings_bp = Blueprint(
    "settings",
    __name__,
    url_prefix="/settings"
)


@settings_bp.route("/")
def index():

    base_dir = Path(__file__).resolve().parent.parent.parent

    monitored_dir = base_dir / "monitored_files"
    database_path = base_dir / "app" / "database" / "file_integrity.db"

    connection = get_connection()

    try:
        total_files = connection.execute(
            "SELECT COUNT(*) FROM file_records"
        ).fetchone()[0]

        total_scans = connection.execute(
            "SELECT COUNT(*) FROM scan_history"
        ).fetchone()[0]

        total_events = connection.execute(
            "SELECT COUNT(*) FROM activity_logs"
        ).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "settings.html",
        app_name="GUJJU CYBERX",
        app_version="1.0.0",
        hash_algorithm="SHA-256",
        monitored_path=str(monitored_dir),
        monitored_exists=monitored_dir.is_dir(),
        database_path=str(database_path),
        database_exists=database_path.is_file(),
        total_files=total_files,
        total_scans=total_scans,
        total_events=total_events
    )
