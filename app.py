import os
from functools import wraps
from pathlib import Path
from io import BytesIO
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from PIL import Image as PILImage
import base64

from analysis import build_report_card, build_simple_insight


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("logged_in"):
            if request.path.startswith("/api/"):
                return {"error": "Not logged in"}, 401
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def generate_pdf_report(report_data: dict) -> BytesIO:
    """Generate a single-page PDF report from report data."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#16324f"),
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=11,
        textColor=colors.HexColor("#16324f"),
        spaceAfter=4,
    )
    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontSize=8,
        spaceAfter=2,
    )

    elements = []

    elements.append(Paragraph("Student Performance Report Card", title_style))
    elements.append(Spacer(1, 0.1 * inch))

    dataset_info = report_data["dataset"]
    data_summary = [
        ["Metric", "Value"],
        ["Total Students", dataset_info["students"]],
        ["Missing Values", dataset_info["missing_values"]],
        ["Subjects Included", dataset_info["subjects"]],
    ]
    table = Table(data_summary, colWidths=[2.5 * inch, 2 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16324f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
            ]
        )
    )
    elements.append(table)
    elements.append(Spacer(1, 0.1 * inch))

    elements.append(Paragraph("Summary Statistics", heading_style))
    summary_cards = report_data["summary_cards"]
    summary_text = "; ".join(
        [f"<b>{card['label']}:</b> {card['value']}" for card in summary_cards[:3]]
    )
    elements.append(Paragraph(summary_text, normal_style))
    elements.append(Spacer(1, 0.1 * inch))

    elements.append(Paragraph("Subject Summary", heading_style))
    subject_rows = [["Subject", "Mean", "Median", "Std Dev", "Min", "Max"]]
    for row in report_data["subject_summary"]:
        subject_rows.append([row["label"], row["mean"], row["median"], row["std_dev"], row["minimum"], row["maximum"]])
    subject_table = Table(subject_rows, colWidths=[1 * inch, 0.8 * inch, 0.8 * inch, 0.8 * inch, 0.6 * inch, 0.6 * inch])
    subject_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1d6f5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("FONTSIZE", (0, 1), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(subject_table)
    elements.append(Spacer(1, 0.1 * inch))

    elements.append(Paragraph("Hypothesis Testing: Test Prep Impact", heading_style))
    hyp_rows = [["Subject", "Completed", "None", "Lift", "Verdict"]]
    for row in report_data["hypothesis_tests"]:
        hyp_rows.append([row["subject"], row["completed_mean"], row["none_mean"], row["lift"], row["verdict"]])
    hyp_table = Table(hyp_rows, colWidths=[1.2 * inch, 0.9 * inch, 0.9 * inch, 0.8 * inch, 0.8 * inch])
    hyp_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d97b4f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("FONTSIZE", (0, 1), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(hyp_table)
    elements.append(Spacer(1, 0.1 * inch))

    elements.append(Paragraph("Key Insights", heading_style))
    takeaways = report_data["takeaways"][:2]
    for i, takeaway in enumerate(takeaways, 1):
        elements.append(Paragraph(f"<b>{i}.</b> {takeaway}", normal_style))

    elements.append(Spacer(1, 0.08 * inch))
    footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    elements.append(Paragraph(footer_text, ParagraphStyle("footer", parent=styles["Normal"], fontSize=7, textColor=colors.grey)))

    doc.build(elements)
    buffer.seek(0)
    return buffer


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")
    app.config["REPORT_DATA_PATH"] = Path(__file__).resolve().parent / "data" / "StudentsPerformance.csv"
    app.config["LOGIN_USERNAME"] = os.getenv("REPORT_USERNAME", "admin")
    app.config["LOGIN_PASSWORD"] = os.getenv("REPORT_PASSWORD", "admin123")

    @app.context_processor
    def inject_auth_context() -> dict:
        return {"current_user": session.get("username")}

    @app.route("/login", methods=["GET", "POST"])
    def login() -> str:
        if session.get("logged_in"):
            return redirect(url_for("index"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            if username == app.config["LOGIN_USERNAME"] and password == app.config["LOGIN_PASSWORD"]:
                session.clear()
                session["logged_in"] = True
                session["username"] = username
                return redirect(url_for("index"))
            flash("Invalid username or password.", "error")

        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout() -> str:
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @login_required
    def index() -> str:
        try:
            report = build_report_card()
            return render_template("index.html", report=report, error=None)
        except FileNotFoundError:
            missing_path = app.config["REPORT_DATA_PATH"]
            return render_template(
                "index.html",
                report=None,
                error=f"Dataset not found. Place StudentsPerformance.csv at {missing_path}.",
            )

    @app.route("/api/insight", methods=["POST"])
    @login_required
    def get_insight():
        """Generate insight for selected subject/factor/group."""
        data = request.get_json() or {}
        subject = data.get("subject", "average_score")
        factor = data.get("factor", "lunch")
        group = data.get("group", "")

        try:
            report_data = build_report_card()
            df = report_data.get("df")
            if df is not None:
                insight = build_simple_insight(df, factor, subject, group)
                return {"success": True, "insight": insight}
            return {"error": "Report not available"}, 500
        except Exception as e:
            return {"error": str(e)}, 500

    @app.route("/download-report")
    @login_required
    def download_report():
        try:
            report_data = build_report_card()
            pdf_buffer = generate_pdf_report(report_data)
            return send_file(
                pdf_buffer,
                mimetype="application/pdf",
                as_attachment=True,
                download_name="student_performance_report.pdf",
            )
        except Exception as e:
            flash(f"Error generating report: {str(e)}", "error")
            return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
