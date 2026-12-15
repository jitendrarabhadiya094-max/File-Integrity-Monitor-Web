from flask import Blueprint, render_template
from app.database.db import get_connection


file_monitoring_bp = Blueprint(
    "file_monitoring",
    __name__,
    url_prefix="/file-monitoring"
)


@file_monitoring_bp.route("/")
def index():

    connection = get_connection()

    try:
        files = connection.execute("""
            SELECT
                file_path,
                file_hash,
                file_size,
                last_status,
                last_scanned
            FROM file_records
            ORDER BY file_path ASC
        """).fetchall()

        total_files = len(files)

        new_files = connection.execute("""
            SELECT COUNT(*)
            FROM file_records
            WHERE last_status = 'NEW'
        """).fetchone()[0]

        modified_files = connection.execute("""
            SELECT COUNT(*)
            FROM file_records
            WHERE last_status = 'MODIFIED'
        """).fetchone()[0]

        unchanged_files = connection.execute("""
            SELECT COUNT(*)
            FROM file_records
            WHERE last_status = 'UNCHANGED'
        """).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "file_monitoring.html",
        files=files,
        total_files=total_files,
        new_files=new_files,
        modified_files=modified_files,
        unchanged_files=unchanged_files
    )
