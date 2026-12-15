import csv
import io
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    send_file
)

from app.database.db import get_connection

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from xml.sax.saxutils import escape


reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/reports"
)


@reports_bp.route("/")
def index():

    connection = get_connection()

    try:
        latest_scan = connection.execute("""
            SELECT *
            FROM scan_history
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

        total_files = connection.execute(
            "SELECT COUNT(*) FROM file_records"
        ).fetchone()[0]

        total_events = connection.execute(
            "SELECT COUNT(*) FROM activity_logs"
        ).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "reports.html",
        latest_scan=latest_scan,
        total_files=total_files,
        total_events=total_events
    )


@reports_bp.route("/export/csv")
def export_csv():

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
            ORDER BY file_path
        """).fetchall()

        logs = connection.execute("""
            SELECT
                file_path,
                event_type,
                event_time
            FROM activity_logs
            ORDER BY id DESC
            LIMIT 100
        """).fetchall()

        latest_scan = connection.execute("""
            SELECT *
            FROM scan_history
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

    finally:
        connection.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["GUJJU CYBERX - FILE INTEGRITY REPORT"])
    writer.writerow(["Generated At", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    writer.writerow([])

    writer.writerow(["LATEST SCAN SUMMARY"])

    if latest_scan:
        writer.writerow(["Total Files", latest_scan["total_files"]])
        writer.writerow(["New Files", latest_scan["new_files"]])
        writer.writerow(["Modified Files", latest_scan["modified_files"]])
        writer.writerow(["Deleted Files", latest_scan["deleted_files"]])
        writer.writerow(["Unchanged Files", latest_scan["unchanged_files"]])
    else:
        writer.writerow(["No scan history available"])

    writer.writerow([])
    writer.writerow([
        "File Path",
        "SHA-256 Hash",
        "File Size (Bytes)",
        "Status",
        "Last Scanned"
    ])

    for file in files:
        writer.writerow([
            file["file_path"],
            file["file_hash"],
            file["file_size"],
            file["last_status"],
            file["last_scanned"]
        ])

    writer.writerow([])
    writer.writerow(["RECENT SECURITY EVENTS"])
    writer.writerow(["File Path", "Event Type", "Event Time"])

    for log in logs:
        writer.writerow([
            log["file_path"],
            log["event_type"],
            log["event_time"]
        ])

    csv_data = io.BytesIO(
        output.getvalue().encode("utf-8-sig")
    )

    output.close()
    csv_data.seek(0)

    return send_file(
        csv_data,
        mimetype="text/csv",
        as_attachment=True,
        download_name="gujju_cyberx_report.csv"
    )


@reports_bp.route("/export/pdf")
def export_pdf():

    connection = get_connection()

    try:
        files = connection.execute("""
            SELECT
                file_path,
                file_hash,
                file_size,
                last_status
            FROM file_records
            ORDER BY file_path
        """).fetchall()

        logs = connection.execute("""
            SELECT
                file_path,
                event_type,
                event_time
            FROM activity_logs
            ORDER BY id DESC
            LIMIT 100
        """).fetchall()

        latest_scan = connection.execute("""
            SELECT *
            FROM scan_history
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

    finally:
        connection.close()

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "GUJJU CYBERX",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "File Integrity Monitor - Security Report",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            "Generated At: " +
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Latest Scan Summary", styles["Heading2"])
    )

    summary_data = [
        ["Metric", "Count"]
    ]

    if latest_scan:
        summary_data.extend([
            ["Total Files", str(latest_scan["total_files"])],
            ["New Files", str(latest_scan["new_files"])],
            ["Modified Files", str(latest_scan["modified_files"])],
            ["Deleted Files", str(latest_scan["deleted_files"])],
            ["Unchanged Files", str(latest_scan["unchanged_files"])]
        ])
    else:
        summary_data.append(["Scan History", "No scans available"])

    summary_table = Table(
        summary_data,
        colWidths=[65 * mm, 35 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 18))

    story.append(
        Paragraph("Current File Records", styles["Heading2"])
    )

    file_data = [[
        "File Path",
        "SHA-256 Hash",
        "Size (Bytes)",
        "Status"
    ]]

    for file in files:
        file_data.append([
            Paragraph(escape(str(file["file_path"]),), styles["BodyText"]),
            Paragraph(escape(str(file["file_hash"])), styles["BodyText"]),
            str(file["file_size"]),
            str(file["last_status"])
        ])

    if not files:
        file_data.append(["No files found", "-", "-", "-"])

    file_table = Table(
        file_data,
        colWidths=[65 * mm, 105 * mm, 30 * mm, 30 * mm],
        repeatRows=1
    )

    file_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))

    story.append(file_table)
    story.append(Spacer(1, 18))

    story.append(
        Paragraph("Recent Security Events", styles["Heading2"])
    )

    log_data = [[
        "File Path",
        "Event Type",
        "Event Time"
    ]]

    for log in logs:
        log_data.append([
            Paragraph(escape(str(log["file_path"])), styles["BodyText"]),
            str(log["event_type"]),
            str(log["event_time"])
        ])

    if not logs:
        log_data.append(["No security events", "-", "-"])

    log_table = Table(
        log_data,
        colWidths=[110 * mm, 45 * mm, 75 * mm],
        repeatRows=1
    )

    log_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))

    story.append(log_table)

    document.build(story)

    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="gujju_cyberx_report.pdf"
    )
