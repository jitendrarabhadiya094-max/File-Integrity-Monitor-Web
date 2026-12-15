from flask import Blueprint, render_template, request
from app.database.db import get_connection

activity_logs_bp = Blueprint(
    "activity_logs",
    __name__,
    url_prefix="/activity-logs"
)


@activity_logs_bp.route("/")
def index():

    connection = get_connection()

    try:
        event_filter = request.args.get("event", "ALL").upper()

        allowed_events = {
            "ALL",
            "NEW",
            "MODIFIED",
            "DELETED",
            "UNCHANGED"
        }

        if event_filter not in allowed_events:
            event_filter = "ALL"

        if event_filter == "ALL":
            logs = connection.execute("""
                SELECT file_path, event_type, event_time
                FROM activity_logs
                ORDER BY id DESC
                LIMIT 200
            """).fetchall()

        else:
            logs = connection.execute("""
                SELECT file_path, event_type, event_time
                FROM activity_logs
                WHERE event_type = ?
                ORDER BY id DESC
                LIMIT 200
            """, (event_filter,)).fetchall()

        total_logs = connection.execute(
            "SELECT COUNT(*) FROM activity_logs"
        ).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "activity_logs.html",
        logs=logs,
        total_logs=total_logs,
        event_filter=event_filter
    )
