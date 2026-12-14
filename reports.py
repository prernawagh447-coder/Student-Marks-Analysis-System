"""
Student Marks Analysis System
Module: reports.py
Generates professional academic PDF marksheets and comprehensive class performance
reports using ReportLab.
"""

import io
from datetime import datetime
from typing import Dict, Any
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from calculations import (
    SUBJECTS,
    SUBJECT_KEYS,
    SUBJECT_MAP,
    PASS_MARKS,
    MAX_MARKS_PER_SUBJECT,
    TOTAL_MAX_MARKS,
    calculate_student_metrics
)


def get_academic_styles():
    """
    Creates and returns custom ParagraphStyles for academic reports.
    """
    styles = getSampleStyleSheet()

    # Custom styles
    styles.add(ParagraphStyle(
        name="CollegeHeader",
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        alignment=1,  # Center
        textColor=colors.HexColor("#1E3A8A")
    ))

    styles.add(ParagraphStyle(
        name="CollegeSubHeader",
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor("#334155")
    ))

    styles.add(ParagraphStyle(
        name="DocTitle",
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        alignment=1,
        textColor=colors.HexColor("#0F172A")
    ))

    styles.add(ParagraphStyle(
        name="MetaLabel",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#1E293B")
    ))

    styles.add(ParagraphStyle(
        name="MetaValue",
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#334155")
    ))

    styles.add(ParagraphStyle(
        name="TableHeader",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.whitesmoke
    ))

    styles.add(ParagraphStyle(
        name="TableCell",
        fontName="Helvetica",
        fontSize=9,
        leading=11,
        alignment=0,
        textColor=colors.HexColor("#1E293B")
    ))

    styles.add(ParagraphStyle(
        name="TableCellCenter",
        fontName="Helvetica",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#1E293B")
    ))

    styles.add(ParagraphStyle(
        name="TableCellBoldCenter",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#0F172A")
    ))

    styles.add(ParagraphStyle(
        name="PassBadge",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#166534")
    ))

    styles.add(ParagraphStyle(
        name="FailBadge",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#991B1B")
    ))

    styles.add(ParagraphStyle(
        name="FooterNote",
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=10,
        alignment=1,
        textColor=colors.HexColor("#64748B")
    ))

    return styles


def generate_marksheet_pdf(student: Dict[str, Any]) -> bytes:
    """
    Generates a professional, college-style PDF marksheet for a single student.
    Returns the PDF file content as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = get_academic_styles()
    story = []

    # 1. Header Section
    story.append(Paragraph("DEPARTMENT OF COMPUTER APPLICATIONS", styles["CollegeHeader"]))
    story.append(Paragraph("NATIONAL INSTITUTE OF TECHNOLOGY & ADVANCED STUDIES", styles["CollegeSubHeader"]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("OFFICIAL STATEMENT OF MARKS & GRADES", styles["DocTitle"]))
    story.append(Paragraph("MASTER OF COMPUTER APPLICATIONS (MCA DEGREE PROGRAM)", styles["CollegeSubHeader"]))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=1, spaceAfter=12))

    # Calculate metrics
    m = calculate_student_metrics(
        float(student.get("python", 0)),
        float(student.get("dbms", 0)),
        float(student.get("networks", 0)),
        float(student.get("web_technology", 0)),
        float(student.get("software_engineering", 0))
    )

    # 2. Student Meta Information Box
    issue_date = datetime.now().strftime("%d-%b-%Y")
    meta_data = [
        [
            Paragraph("<b>Roll Number:</b>", styles["MetaLabel"]),
            Paragraph(str(student.get("roll_no", "")).upper(), styles["MetaValue"]),
            Paragraph("<b>Academic Year:</b>", styles["MetaLabel"]),
            Paragraph("2025 – 2026", styles["MetaValue"]),
        ],
        [
            Paragraph("<b>Student Name:</b>", styles["MetaLabel"]),
            Paragraph(str(student.get("name", "")), styles["MetaValue"]),
            Paragraph("<b>Date of Issue:</b>", styles["MetaLabel"]),
            Paragraph(issue_date, styles["MetaValue"]),
        ],
        [
            Paragraph("<b>Class / Program:</b>", styles["MetaLabel"]),
            Paragraph(str(student.get("class_name", "MCA")), styles["MetaValue"]),
            Paragraph("<b>Semester:</b>", styles["MetaLabel"]),
            Paragraph(str(student.get("semester", "Semester 1")), styles["MetaValue"]),
        ]
    ]

    meta_table = Table(meta_data, colWidths=[1.3 * inch, 2.3 * inch, 1.3 * inch, 2.1 * inch])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 16))

    # 3. Marks Breakdown Table
    table_data = [
        [
            Paragraph("Course Code", styles["TableHeader"]),
            Paragraph("Subject Title", styles["TableHeader"]),
            Paragraph("Max Marks", styles["TableHeader"]),
            Paragraph("Min Pass", styles["TableHeader"]),
            Paragraph("Marks Obtained", styles["TableHeader"]),
            Paragraph("Result", styles["TableHeader"]),
        ]
    ]

    subject_codes = ["MCA101", "MCA102", "MCA103", "MCA104", "MCA105"]
    for idx, (sub_name, sub_key) in enumerate(zip(SUBJECTS, SUBJECT_KEYS)):
        score = float(student.get(sub_key, 0))
        passed_sub = score >= PASS_MARKS
        res_style = styles["PassBadge"] if passed_sub else styles["FailBadge"]
        res_text = "PASS" if passed_sub else "FAIL"

        table_data.append([
            Paragraph(subject_codes[idx], styles["TableCellCenter"]),
            Paragraph(sub_name, styles["TableCell"]),
            Paragraph("100", styles["TableCellCenter"]),
            Paragraph(str(PASS_MARKS), styles["TableCellCenter"]),
            Paragraph(f"{score:.1f}", styles["TableCellBoldCenter"]),
            Paragraph(res_text, res_style),
        ])

    # Total row
    table_data.append([
        Paragraph("<b>TOTAL</b>", styles["TableCellCenter"]),
        Paragraph("<b>Aggregate Across 5 Courses</b>", styles["TableCell"]),
        Paragraph(f"<b>{TOTAL_MAX_MARKS}</b>", styles["TableCellCenter"]),
        Paragraph("<b>175</b>", styles["TableCellCenter"]),
        Paragraph(f"<b>{m['total']:.1f}</b>", styles["TableCellBoldCenter"]),
        Paragraph(f"<b>{m['result'].upper()}</b>", styles["PassBadge"] if m['result'] == "Pass" else styles["FailBadge"]),
    ])

    marks_table = Table(
        table_data,
        colWidths=[1.0 * inch, 2.7 * inch, 0.8 * inch, 0.8 * inch, 1.0 * inch, 0.9 * inch]
    )
    marks_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94A3B8")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
    ]))
    story.append(marks_table)
    story.append(Spacer(1, 14))

    # 4. Result Summary Box
    summary_data = [
        [
            Paragraph("<b>Overall Percentage:</b>", styles["MetaLabel"]),
            Paragraph(f"<b>{m['percentage']:.2f}%</b>", styles["MetaValue"]),
            Paragraph("<b>Assigned Grade:</b>", styles["MetaLabel"]),
            Paragraph(f"<b>{m['grade']}</b>", styles["MetaValue"]),
        ],
        [
            Paragraph("<b>Final Result:</b>", styles["MetaLabel"]),
            Paragraph(
                f"<font color='{'#15803D' if m['result'] == 'Pass' else '#B91C1C'}'><b>{m['result'].upper()}</b></font>",
                styles["MetaValue"]
            ),
            Paragraph("<b>Remarks:</b>", styles["MetaLabel"]),
            Paragraph(f"<b>{m['remark']}</b>", styles["MetaValue"]),
        ]
    ]
    summary_table = Table(summary_data, colWidths=[1.5 * inch, 2.0 * inch, 1.5 * inch, 2.2 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 16))

    # 5. Grading Legend & Criteria
    legend_text = (
        "<b>Grading System Legend:</b> "
        "A+ (≥ 90%) | A (80–89%) | B+ (70–79%) | B (60–69%) | C (50–59%) | D (35–49%) | F (&lt; 35% or subject fail)<br/>"
        "<i>Passing Rule: Minimum 35 marks in each individual subject is strictly required to pass.</i>"
    )
    story.append(Paragraph(legend_text, styles["FooterNote"]))
    story.append(Spacer(1, 30))

    # 6. Signature Block
    sig_data = [
        [
            Paragraph("<b>Prepared & Verified By</b>", styles["TableCellCenter"]),
            Paragraph("<b>Class Coordinator</b>", styles["TableCellCenter"]),
            Paragraph("<b>Controller of Examinations</b>", styles["TableCellCenter"])
        ],
        [
            Spacer(1, 24),
            Spacer(1, 24),
            Spacer(1, 24)
        ],
        [
            Paragraph("Academic Section", styles["FooterNote"]),
            Paragraph("Department of MCA", styles["FooterNote"]),
            Paragraph("Seal & Authorized Signature", styles["FooterNote"])
        ]
    ]
    sig_table = Table(sig_data, colWidths=[2.4 * inch, 2.4 * inch, 2.4 * inch])
    sig_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(KeepTogether(sig_table))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_full_report_pdf(students_df: pd.DataFrame) -> bytes:
    """
    Generates a master class-wide academic performance report in PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = get_academic_styles()
    story = []

    # 1. Header
    story.append(Paragraph("STUDENT MARKS ANALYSIS SYSTEM", styles["CollegeHeader"]))
    story.append(Paragraph("Department of Computer Applications • MCA Program Master Report", styles["CollegeSubHeader"]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", styles["FooterNote"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=4, spaceAfter=10))

    if students_df is None or students_df.empty:
        story.append(Paragraph("No student records available.", styles["DocTitle"]))
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    # 2. Executive Metrics Summary
    total_count = len(students_df)
    passed_count = int((students_df["Result"] == "Pass").sum())
    failed_count = int((students_df["Result"] == "Fail").sum())
    pass_pct = (passed_count / total_count * 100.0) if total_count > 0 else 0.0
    avg_pct = students_df["Percentage"].mean()
    high_pct = students_df["Percentage"].max()

    summary_data = [
        [
            Paragraph("Total Students", styles["TableHeader"]),
            Paragraph("Passed", styles["TableHeader"]),
            Paragraph("Failed", styles["TableHeader"]),
            Paragraph("Pass Percentage", styles["TableHeader"]),
            Paragraph("Class Average", styles["TableHeader"]),
            Paragraph("Highest Score", styles["TableHeader"]),
        ],
        [
            Paragraph(str(total_count), styles["TableCellBoldCenter"]),
            Paragraph(str(passed_count), styles["TableCellBoldCenter"]),
            Paragraph(str(failed_count), styles["TableCellBoldCenter"]),
            Paragraph(f"{pass_pct:.1f}%", styles["TableCellBoldCenter"]),
            Paragraph(f"{avg_pct:.2f}%", styles["TableCellBoldCenter"]),
            Paragraph(f"{high_pct:.2f}%", styles["TableCellBoldCenter"]),
        ]
    ]
    summary_table = Table(summary_data, colWidths=[1.2 * inch] * 6)
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94A3B8")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 14))

    # 3. Master Roster Table
    story.append(Paragraph("<b>Student Master Scorecard</b>", styles["DocTitle"]))
    story.append(Spacer(1, 6))

    roster_data = [
        [
            Paragraph("Roll No", styles["TableHeader"]),
            Paragraph("Student Name", styles["TableHeader"]),
            Paragraph("Py", styles["TableHeader"]),
            Paragraph("DB", styles["TableHeader"]),
            Paragraph("CN", styles["TableHeader"]),
            Paragraph("WT", styles["TableHeader"]),
            Paragraph("SE", styles["TableHeader"]),
            Paragraph("Total", styles["TableHeader"]),
            Paragraph("%", styles["TableHeader"]),
            Paragraph("Grade", styles["TableHeader"]),
            Paragraph("Result", styles["TableHeader"]),
        ]
    ]

    for _, row in students_df.iterrows():
        is_pass = str(row.get("Result", "")).strip().title() == "Pass"
        res_style = styles["PassBadge"] if is_pass else styles["FailBadge"]

        roster_data.append([
            Paragraph(str(row.get("roll_no", "")), styles["TableCellCenter"]),
            Paragraph(str(row.get("name", ""))[:18], styles["TableCell"]),
            Paragraph(f"{float(row.get('python', 0)):.0f}", styles["TableCellCenter"]),
            Paragraph(f"{float(row.get('dbms', 0)):.0f}", styles["TableCellCenter"]),
            Paragraph(f"{float(row.get('networks', 0)):.0f}", styles["TableCellCenter"]),
            Paragraph(f"{float(row.get('web_technology', 0)):.0f}", styles["TableCellCenter"]),
            Paragraph(f"{float(row.get('software_engineering', 0)):.0f}", styles["TableCellCenter"]),
            Paragraph(f"{float(row.get('Total', 0)):.0f}", styles["TableCellBoldCenter"]),
            Paragraph(f"{float(row.get('Percentage', 0)):.1f}%", styles["TableCellCenter"]),
            Paragraph(str(row.get("Grade", "")), styles["TableCellBoldCenter"]),
            Paragraph(str(row.get("Result", "")).upper(), res_style),
        ])

    roster_table = Table(
        roster_data,
        colWidths=[0.8 * inch, 1.6 * inch, 0.45 * inch, 0.45 * inch, 0.45 * inch, 0.45 * inch, 0.45 * inch, 0.65 * inch, 0.65 * inch, 0.55 * inch, 0.7 * inch]
    )
    roster_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]))
    story.append(roster_table)
    story.append(Spacer(1, 15))

    # 4. Subject Averages Table
    story.append(Paragraph("<b>Subject Performance Summary</b>", styles["DocTitle"]))
    story.append(Spacer(1, 4))

    sub_summary_data = [
        [
            Paragraph("Subject Title", styles["TableHeader"]),
            Paragraph("Avg Marks", styles["TableHeader"]),
            Paragraph("Highest Marks", styles["TableHeader"]),
            Paragraph("Lowest Marks", styles["TableHeader"]),
            Paragraph("Passing Rate", styles["TableHeader"]),
        ]
    ]

    for sub_name, sub_key in zip(SUBJECTS, SUBJECT_KEYS):
        series = pd.to_numeric(students_df[sub_key], errors="coerce").fillna(0)
        s_avg = series.mean()
        s_max = series.max()
        s_min = series.min()
        s_pass_rate = (series.ge(PASS_MARKS).sum() / len(series) * 100.0) if len(series) > 0 else 0.0

        sub_summary_data.append([
            Paragraph(sub_name, styles["TableCell"]),
            Paragraph(f"{s_avg:.2f}", styles["TableCellCenter"]),
            Paragraph(f"{s_max:.1f}", styles["TableCellCenter"]),
            Paragraph(f"{s_min:.1f}", styles["TableCellCenter"]),
            Paragraph(f"{s_pass_rate:.1f}%", styles["TableCellBoldCenter"]),
        ])

    sub_table = Table(sub_summary_data, colWidths=[2.5 * inch, 1.2 * inch, 1.2 * inch, 1.2 * inch, 1.1 * inch])
    sub_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#334155")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(sub_table)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

