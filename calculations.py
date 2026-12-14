"""
Student Marks Analysis System
Module: calculations.py
Handles all mathematical calculations, grading scales, pass/fail evaluations,
and DataFrame enrichment following the academic syllabus guidelines.
"""

from typing import Dict, Any, Tuple
import pandas as pd

SUBJECTS = [
    "Python",
    "Database Management",
    "Computer Networks",
    "Web Technology",
    "Software Engineering"
]

SUBJECT_KEYS = [
    "python",
    "dbms",
    "networks",
    "web_technology",
    "software_engineering"
]

SUBJECT_MAP = {
    "python": "Python",
    "dbms": "Database Management",
    "networks": "Computer Networks",
    "web_technology": "Web Technology",
    "software_engineering": "Software Engineering"
}

PASS_MARKS = 35
MAX_MARKS_PER_SUBJECT = 100
TOTAL_MAX_MARKS = len(SUBJECT_KEYS) * MAX_MARKS_PER_SUBJECT  # 500


def grade_for(percentage: float, passed: bool) -> str:
    """
    Determine letter grade based on percentage and pass/fail status.
    Passing criteria: student must pass in all subjects (>= 35).
    If student fails any subject, the final result is Fail and Grade is F.
    """
    if not passed:
        return "F"
    if percentage >= 90.0:
        return "A+"
    if percentage >= 80.0:
        return "A"
    if percentage >= 70.0:
        return "B+"
    if percentage >= 60.0:
        return "B"
    if percentage >= 50.0:
        return "C"
    if percentage >= 35.0:
        return "D"
    return "F"


def get_performance_remark(percentage: float, result: str) -> str:
    """
    Returns an academic performance descriptor.
    """
    if result != "Pass":
        return "Needs Improvement (Arrear / Supplementary)"
    if percentage >= 75.0:
        return "Passed with Distinction"
    if percentage >= 60.0:
        return "Passed with First Class"
    if percentage >= 50.0:
        return "Passed with Second Class"
    return "Passed with Third / Pass Class"


def calculate_student_metrics(
    python: float,
    dbms: float,
    networks: float,
    web_tech: float,
    soft_eng: float
) -> Dict[str, Any]:
    """
    Calculate metrics for a single student record.
    """
    marks = [python, dbms, networks, web_tech, soft_eng]
    total = round(float(sum(marks)), 2)
    percentage = round(float(total / TOTAL_MAX_MARKS * 100.0), 2)
    passed = all(mark >= PASS_MARKS for mark in marks)
    result = "Pass" if passed else "Fail"
    grade = grade_for(percentage, passed)
    remark = get_performance_remark(percentage, result)

    subject_status = {
        "Python": "Pass" if python >= PASS_MARKS else "Fail",
        "Database Management": "Pass" if dbms >= PASS_MARKS else "Fail",
        "Computer Networks": "Pass" if networks >= PASS_MARKS else "Fail",
        "Web Technology": "Pass" if web_tech >= PASS_MARKS else "Fail",
        "Software Engineering": "Pass" if soft_eng >= PASS_MARKS else "Fail",
    }

    return {
        "total": total,
        "max_marks": TOTAL_MAX_MARKS,
        "percentage": percentage,
        "result": result,
        "grade": grade,
        "remark": remark,
        "subject_status": subject_status
    }


def enrich_results(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enriches a raw students DataFrame with Total, Percentage, Result, Grade, and Remark.
    Preserves all original columns and adds standard calculated columns.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    df = df.copy()

    # Ensure numeric types
    for key in SUBJECT_KEYS:
        if key in df.columns:
            df[key] = pd.to_numeric(df[key], errors="coerce").fillna(0.0)

    # Calculate Total Marks
    df["Total"] = df[SUBJECT_KEYS].sum(axis=1).round(2)

    # Calculate Percentage out of 500
    df["Percentage"] = (df["Total"] / TOTAL_MAX_MARKS * 100.0).round(2)

    # Determine Pass/Fail (Minimum 35 in every subject)
    all_passed = df[SUBJECT_KEYS].ge(PASS_MARKS).all(axis=1)
    df["Result"] = all_passed.map({True: "Pass", False: "Fail"})

    # Assign Grade
    df["Grade"] = df.apply(
        lambda row: grade_for(row["Percentage"], row["Result"] == "Pass"),
        axis=1
    )

    # Academic Remark
    df["Remark"] = df.apply(
        lambda row: get_performance_remark(row["Percentage"], row["Result"]),
        axis=1
    )

    return df

