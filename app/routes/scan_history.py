from flask import Blueprint, render_template
from app.database.db import get_connection


scan_history_bp = Blueprint(
    "scan_history",
    __name__,
    url_prefix="/scan-history"
)


@scan_history_bp.route("/")
def index():

    connection = get_connection()

    try:
        # Get total number of scans
        total_scans = connection.execute(
            "SELECT COUNT(*) FROM scan_history"
        ).fetchone()[0]

        # Get latest scan records
        scans = connection.execute("""
            SELECT
                id,
                scan_time,
                total_files,
                new_files,
                modified_files,
                deleted_files,
                unchanged_files
            FROM scan_history
            ORDER BY id DESC
            LIMIT 100
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "scan_history.html",
        scans=scans,
        total_scans=total_scans
    )
