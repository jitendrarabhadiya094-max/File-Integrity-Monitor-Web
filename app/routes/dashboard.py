import logging
from pathlib import Path

from flask import Blueprint, render_template, redirect, url_for, flash

from app.core.monitor import scan_directory
from app.database.db import get_connection


dashboard_bp = Blueprint("dashboard", __name__)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MONITORED_DIR = BASE_DIR / "monitored_files"

LOG_DIR = BASE_DIR / "app" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("dashboard")

if not logger.handlers:
    file_handler = logging.FileHandler(
        LOG_DIR / "dashboard.log",
        encoding="utf-8"
    )

    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
    )

    logger.addHandler(file_handler)

logger.setLevel(logging.INFO)


@dashboard_bp.route("/")
def index():

    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM file_records ORDER BY file_path"
        ).fetchall()

        files = {}

        for row in rows:
            files[row["file_path"]] = {
                "hash": row["file_hash"],
                "size": row["file_size"],
                "status": row["last_status"]
            }

        latest_scan = connection.execute("""
            SELECT *
            FROM scan_history
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

        if latest_scan:
            new_count = latest_scan["new_files"]
            modified_count = latest_scan["modified_files"]
            deleted_count = latest_scan["deleted_files"]
        else:
            new_count = 0
            modified_count = 0
            deleted_count = 0

        return render_template(
            "index.html",
            files=files,
            total_files=len(files),
            protected_files=len(files),
            modified_files=modified_count,
            deleted_files=deleted_count,
            new_files=new_count
        )

    finally:
        connection.close()


@dashboard_bp.route("/scan-now", methods=["POST"])
def scan_now():

    connection = get_connection()

    try:
        scanned_files = scan_directory(MONITORED_DIR)

        rows = connection.execute(
            "SELECT * FROM file_records"
        ).fetchall()

        previous_files = {
            row["file_path"]: row for row in rows
        }

        current_paths = set(scanned_files.keys())
        previous_paths = set(previous_files.keys())

        new_count = 0
        modified_count = 0
        deleted_count = 0
        unchanged_count = 0

        for file_path, file_info in scanned_files.items():

            current_hash = file_info["hash"]
            file_size = file_info["size"]

            if file_path not in previous_files:
                status = "NEW"
                new_count += 1

            elif previous_files[file_path]["file_hash"] != current_hash:
                status = "MODIFIED"
                modified_count += 1

            else:
                status = "UNCHANGED"
                unchanged_count += 1

            if status in ("NEW", "MODIFIED"):
                connection.execute("""
                    INSERT INTO activity_logs
                    (file_path, event_type)
                    VALUES (?, ?)
                """, (file_path, status))

            connection.execute("""
                INSERT INTO file_records
                (file_path, file_hash, file_size, last_status)
                VALUES (?, ?, ?, ?)

                ON CONFLICT(file_path)
                DO UPDATE SET
                    file_hash = excluded.file_hash,
                    file_size = excluded.file_size,
                    last_status = excluded.last_status,
                    last_scanned = CURRENT_TIMESTAMP
            """, (
                file_path,
                current_hash,
                file_size,
                status
            ))

        deleted_files = previous_paths - current_paths

        for file_path in deleted_files:

            deleted_count += 1

            connection.execute("""
                INSERT INTO activity_logs
                (file_path, event_type)
                VALUES (?, 'DELETED')
            """, (file_path,))

            connection.execute(
                "DELETE FROM file_records WHERE file_path = ?",
                (file_path,)
            )

        connection.execute("""
            INSERT INTO scan_history
            (
                total_files,
                new_files,
                modified_files,
                deleted_files,
                unchanged_files
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            len(scanned_files),
            new_count,
            modified_count,
            deleted_count,
            unchanged_count
        ))

        connection.commit()

        logger.info(
            "Scan completed: total=%s, new=%s, modified=%s, deleted=%s, unchanged=%s",
            len(scanned_files),
            new_count,
            modified_count,
            deleted_count,
            unchanged_count
        )

        flash(
            "File scan completed successfully!",
            "success"
        )

    except Exception:
        connection.rollback()

        logger.exception("File scan failed.")

        flash(
            "Scan failed. Please check the application logs.",
            "error"
        )

    finally:
        connection.close()

    return redirect(url_for("dashboard.index"))
