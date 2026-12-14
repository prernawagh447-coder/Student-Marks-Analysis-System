"""
Student Marks Analysis System
Module: import_export.py
Handles bulk student record import (CSV & Excel) with pre-validation,
duplicate checks, downloadable templates, and export utilities.
"""

import io
from typing import Tuple, List, Dict, Any, Optional
import pandas as pd
import streamlit as st
from calculations import SUBJECT_KEYS, PASS_MARKS, calculate_student_metrics, enrich_results
from database import get_connection, roll_number_exists, add_student, fetch_students


# Standard column mappings to allow flexible column naming in uploaded files
COLUMN_ALIASES = {
    "roll_no": ["roll_no", "roll no", "roll number", "rollno", "reg_no", "registration_no"],
    "name": ["name", "student name", "student_name", "full name", "fullname"],
    "class_name": ["class_name", "class", "course", "program", "class / semester", "class_semester"],
    "semester": ["semester", "sem", "term"],
    "python": ["python", "python programming", "python marks", "py"],
    "dbms": ["dbms", "database management", "database management system", "database", "dbms marks"],
    "networks": ["networks", "computer networks", "network", "cn", "computer network"],
    "web_technology": ["web_technology", "web technology", "web tech", "wt", "web"],
    "software_engineering": ["software_engineering", "software engineering", "se", "soft_eng"]
}


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalizes dataframe columns based on recognized aliases.
    """
    col_mapping = {}
    for col in df.columns:
        clean_col = str(col).strip().lower()
        matched = False
        for standard_key, aliases in COLUMN_ALIASES.items():
            if clean_col in aliases:
                col_mapping[col] = standard_key
                matched = True
                break
        if not matched:
            col_mapping[col] = clean_col
    return df.rename(columns=col_mapping)


def generate_sample_csv() -> str:
    """
    Generate sample CSV template as a string.
    """
    sample_df = pd.DataFrame([
        {
            "Roll Number": "MCA101",
            "Student Name": "Aarav Patil",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 82.0,
            "Database Management": 76.0,
            "Computer Networks": 85.0,
            "Web Technology": 79.0,
            "Software Engineering": 88.0
        },
        {
            "Roll Number": "MCA102",
            "Student Name": "Riya Shah",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 68.0,
            "Database Management": 72.0,
            "Computer Networks": 65.0,
            "Web Technology": 74.0,
            "Software Engineering": 70.0
        },
        {
            "Roll Number": "MCA103",
            "Student Name": "Om Joshi",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 55.0,
            "Database Management": 32.0,
            "Computer Networks": 60.0,
            "Web Technology": 58.0,
            "Software Engineering": 62.0
        }
    ])
    return sample_df.to_csv(index=False)


def generate_sample_excel() -> bytes:
    """
    Generate sample Excel template as bytes.
    """
    output = io.BytesIO()
    sample_df = pd.DataFrame([
        {
            "Roll Number": "MCA101",
            "Student Name": "Aarav Patil",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 82.0,
            "Database Management": 76.0,
            "Computer Networks": 85.0,
            "Web Technology": 79.0,
            "Software Engineering": 88.0
        },
        {
            "Roll Number": "MCA102",
            "Student Name": "Riya Shah",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 68.0,
            "Database Management": 72.0,
            "Computer Networks": 65.0,
            "Web Technology": 74.0,
            "Software Engineering": 70.0
        },
        {
            "Roll Number": "MCA103",
            "Student Name": "Om Joshi",
            "Class": "MCA I Semester",
            "Semester": "Semester 1",
            "Python": 55.0,
            "Database Management": 32.0,
            "Computer Networks": 60.0,
            "Web Technology": 58.0,
            "Software Engineering": 62.0
        }
    ])
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        sample_df.to_excel(writer, index=False, sheet_name="Students_Template")
    return output.getvalue()


def export_dataframe_to_excel(df: pd.DataFrame, sheet_name: str = "Student_Records") -> bytes:
    """
    Export DataFrame to formatted Excel workbook bytes.
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return output.getvalue()


def validate_import_data(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, Any]], Dict[str, int]]:
    """
    Validates uploaded raw student dataframe row by row.
    Returns:
    - preview_df with Status and Validation Note
    - list of valid student dicts ready for insertion
    - summary counts dict
    """
    df = normalize_column_names(raw_df)

    required_keys = ["roll_no", "name", "python", "dbms", "networks", "web_technology", "software_engineering"]
    missing_required = [k for k in required_keys if k not in df.columns]

    if missing_required:
        raise ValueError(f"Uploaded file is missing required columns: {', '.join(missing_required)}")

    valid_students: List[Dict[str, Any]] = []
    statuses: List[str] = []
    notes: List[str] = []
    seen_in_file = set()

    counts = {
        "total": len(df),
        "valid": 0,
        "duplicate_db": 0,
        "duplicate_file": 0,
        "invalid": 0
    }

    for idx, row in df.iterrows():
        raw_roll = str(row.get("roll_no", "")).strip().upper()
        raw_name = str(row.get("name", "")).strip()
        raw_class = str(row.get("class_name", "MCA I Semester")).strip()
        raw_sem = str(row.get("semester", "Semester 1")).strip()

        # Check empty roll/name
        if not raw_roll or raw_roll == "NAN":
            statuses.append("❌ Invalid")
            notes.append("Empty or missing Roll Number")
            counts["invalid"] += 1
            continue

        if not raw_name or raw_name == "NAN":
            statuses.append("❌ Invalid")
            notes.append("Missing Student Name")
            counts["invalid"] += 1
            continue

        # Duplicate check in uploaded file
        if raw_roll in seen_in_file:
            statuses.append("⚠️ Duplicate (File)")
            notes.append("Duplicate roll number within this file")
            counts["duplicate_file"] += 1
            continue
        seen_in_file.add(raw_roll)

        # Duplicate check against DB
        if roll_number_exists(raw_roll):
            statuses.append("⚠️ Duplicate (DB)")
            notes.append("Roll number already exists in database")
            counts["duplicate_db"] += 1
            continue

        # Validate marks
        marks_dict = {}
        marks_error = None
        for key in SUBJECT_KEYS:
            val = row.get(key)
            try:
                numeric_val = float(val)
                if numeric_val < 0.0 or numeric_val > 100.0:
                    marks_error = f"{key} mark ({numeric_val}) out of 0-100 range"
                    break
                marks_dict[key] = round(numeric_val, 2)
            except (ValueError, TypeError):
                marks_error = f"Invalid non-numeric value for {key}"
                break

        if marks_error:
            statuses.append("❌ Invalid")
            notes.append(marks_error)
            counts["invalid"] += 1
            continue

        # Valid Record
        statuses.append("✅ Valid")
        notes.append("Ready to import")
        counts["valid"] += 1

        valid_students.append({
            "roll_no": raw_roll,
            "name": raw_name,
            "class_name": raw_class if raw_class and raw_class != "NAN" else "MCA I Semester",
            "semester": raw_sem if raw_sem and raw_sem != "NAN" else "Semester 1",
            **marks_dict
        })

    preview_df = df.copy()
    preview_df.insert(0, "Import Status", statuses)
    preview_df["Validation Note"] = notes

    return preview_df, valid_students, counts


def render_bulk_import_view():
    """
    Renders the Bulk Import module UI in Streamlit.
    """
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">📥 Bulk Student Import</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                Quickly import multiple student records and marks from CSV or Excel (.xlsx) files.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Downloadable Sample Templates Card
    st.markdown("##### 📁 Download Sample Import Templates")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.download_button(
            label="📄 Download Sample CSV Template",
            data=generate_sample_csv(),
            file_name="sample_students_template.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col_t2:
        st.download_button(
            label="📊 Download Sample Excel Template (.xlsx)",
            data=generate_sample_excel(),
            file_name="sample_students_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    st.markdown("---")
    st.markdown("##### 📤 Upload Student Dataset")

    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="Upload CSV or Excel file with roll_no, name, class_name, and 5 subject marks."
    )

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                raw_df = pd.read_csv(uploaded_file)
            else:
                raw_df = pd.read_excel(uploaded_file)

            st.write(f"📂 Loaded file: **{uploaded_file.name}** ({len(raw_df)} rows detected)")

            # Validate uploaded records
            preview_df, valid_students, counts = validate_import_data(raw_df)

            # Display validation summary metrics
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Total Rows", counts["total"])
            m2.metric("Valid to Import", counts["valid"])
            m3.metric("DB Duplicates", counts["duplicate_db"])
            m4.metric("File Duplicates", counts["duplicate_file"])
            m5.metric("Invalid Format", counts["invalid"])

            st.markdown("##### 🔍 Pre-Import Preview & Validation Audit")
            st.dataframe(preview_df, use_container_width=True, hide_index=True)

            if counts["valid"] > 0:
                st.info(f"💡 Click below to import **{counts['valid']} valid records** into SQLite database.")
                if st.button("🚀 Confirm & Import Valid Records", type="primary", use_container_width=True):
                    saved_count = 0
                    error_count = 0
                    for student in valid_students:
                        success, _ = add_student(
                            roll_no=student["roll_no"],
                            name=student["name"],
                            class_name=student["class_name"],
                            semester=student["semester"],
                            python=student["python"],
                            dbms=student["dbms"],
                            networks=student["networks"],
                            web_tech=student["web_technology"],
                            soft_eng=student["software_engineering"]
                        )
                        if success:
                            saved_count += 1
                        else:
                            error_count += 1

                    st.success(f"🎉 Successfully imported {saved_count} student records into the database!")
                    if error_count > 0:
                        st.warning(f"⚠️ {error_count} records could not be saved.")
                    st.balloons()
            else:
                st.warning("⚠️ No valid records to import. Please review the validation notes above and correct the file.")

        except Exception as e:
            st.error(f"❌ Error reading or validating file: {str(e)}")

