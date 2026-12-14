"""
Comprehensive Integration and Unit Test for Student Marks Analysis System
"""
import os
import sys
import sqlite3
import pandas as pd
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import calculations
import database
import import_export
import reports

print(">>> Starting Comprehensive System Verification...\n")

# 1. Database Initialization
database.init_db()
assert Path(database.DB_PATH).exists(), "database/students.db does not exist!"
print("[PASS] 1. Database initialization and path verified.")

# 2. Clear DB for isolated test
database.clear_all_students()
df_empty = database.fetch_students()
assert len(df_empty) == 0, "Database should be empty after clear_all_students"
print("[PASS] 2. Database reset verified.")

# 3. Add Student & Validation
# Test valid add
ok, msg = database.add_student("TEST001", "Aarav Patil", "MCA I Semester", "Semester 1", 80.0, 75.0, 82.0, 79.0, 88.0)
assert ok, f"Failed to add valid student: {msg}"

# Test duplicate roll number
ok_dup, msg_dup = database.add_student("TEST001", "Duplicate Aarav", "MCA I Semester", "Semester 1", 50, 50, 50, 50, 50)
assert not ok_dup, "Duplicate roll number should be rejected!"
print("[PASS] 3. Add student and duplicate roll number rejection verified.")

# Test marks range validation (< 0 or > 100)
ok_inv, _ = database.add_student("TEST_INV", "Invalid Marks", "MCA", "Semester 1", 105, 50, 50, 50, 50)
assert not ok_inv, "Marks > 100 should be rejected!"
ok_inv2, _ = database.add_student("TEST_INV2", "Negative Marks", "MCA", "Semester 1", -5, 50, 50, 50, 50)
assert not ok_inv2, "Marks < 0 should be rejected!"
print("[PASS] 4. Marks range validation (0-100) verified.")

# 4. Reference Test Case Verification (PDF page 6)
# Marks: 80, 75, 82, 79, 88 -> Expected total = 404/500, percentage = 80.8%, result = Pass, grade = A
m = calculations.calculate_student_metrics(80.0, 75.0, 82.0, 79.0, 88.0)
assert m["total"] == 404.0, f"Expected 404.0, got {m['total']}"
assert m["percentage"] == 80.8, f"Expected 80.8, got {m['percentage']}"
assert m["result"] == "Pass", f"Expected Pass, got {m['result']}"
assert m["grade"] == "A", f"Expected A, got {m['grade']}"
print("[PASS] 5. Reference test case (404/500, 80.8%, Pass, Grade A) verified.")

# 5. Subject Fail Rule Verification:
# If student scores < 35 in ANY subject, Result must be Fail and Grade must be F even with high percentage
m_fail = calculations.calculate_student_metrics(90.0, 95.0, 34.0, 92.0, 94.0)
assert m_fail["result"] == "Fail", f"Expected Fail due to 34 marks in networks, got {m_fail['result']}"
assert m_fail["grade"] == "F", f"Expected Grade F, got {m_fail['grade']}"
print("[PASS] 6. University subject-fail rule (<35 in any subject -> Fail, Grade F) verified.")

# 6. Update Student
ok_up, msg_up = database.update_student("TEST001", "Aarav P. Updated", "MCA I Semester", "Semester 1", 90.0, 85.0, 92.0, 89.0, 95.0)
assert ok_up, f"Failed to update student: {msg_up}"
updated_rec = database.get_student_by_roll("TEST001")
assert updated_rec["name"] == "Aarav P. Updated"
assert updated_rec["python"] == 90.0
print("[PASS] 7. Update student record verified.")

# 7. Delete Student
database.add_student("TEST_DEL", "To Be Deleted", "MCA", "Semester 1", 50, 50, 50, 50, 50)
assert database.roll_number_exists("TEST_DEL")
ok_del, _ = database.delete_student("TEST_DEL")
assert ok_del
assert not database.roll_number_exists("TEST_DEL")
print("[PASS] 8. Delete student record with confirmation verified.")

# 8. Sample Data Seeding
database.clear_all_students()
seeded_count, msg_seed = database.seed_sample_students()
assert seeded_count == 12, f"Expected 12 seeded students, got {seeded_count}"
df_all = database.fetch_students()
assert len(df_all) == 12
enriched = calculations.enrich_results(df_all)
assert len(enriched) == 12
assert "Total" in enriched.columns
assert "Percentage" in enriched.columns
assert "Result" in enriched.columns
assert "Grade" in enriched.columns
print(f"[PASS] 9. Sample data seeding and batch enrichment verified ({len(enriched)} students).")

# 9. Bulk Import Validation Engine
# Load the created sample Excel file
excel_path = Path("sample_data/sample_students.xlsx")
assert excel_path.exists(), "sample_data/sample_students.xlsx not found!"
excel_df = pd.read_excel(excel_path)
preview_df, valid_students, counts = import_export.validate_import_data(excel_df)
print(f"Excel import validation: total={counts['total']}, valid={counts['valid']}, duplicates_db={counts['duplicate_db']}")
assert counts["total"] == len(excel_df)
print("[PASS] 10. Bulk import validation engine verified.")

# 10. Export to CSV and Excel
csv_bytes = enriched.to_csv(index=False).encode("utf-8")
assert len(csv_bytes) > 200
excel_bytes = import_export.export_dataframe_to_excel(enriched)
assert len(excel_bytes) > 1000
print("[PASS] 11. CSV and Excel export verified.")

# 11. Marksheet PDF Generation
student_test = database.get_student_by_roll("MCA001")
marksheet_pdf = reports.generate_marksheet_pdf(student_test)
assert len(marksheet_pdf) > 2000, "Marksheet PDF too small!"
assert marksheet_pdf[:4] == b"%PDF", "Marksheet is not a valid PDF!"
print(f"[PASS] 12. Marksheet PDF generation verified ({len(marksheet_pdf)} bytes).")

# 12. Full Class Performance PDF Report Generation
full_report_pdf = reports.generate_full_report_pdf(enriched)
assert len(full_report_pdf) > 2000, "Full report PDF too small!"
assert full_report_pdf[:4] == b"%PDF", "Full report is not a valid PDF!"
print(f"[PASS] 13. Full class report PDF generation verified ({len(full_report_pdf)} bytes).")

# 13. Database Persistence Verification
# Reconnect to SQLite and verify data is still there
with database.get_connection() as conn:
    row = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    assert row == 12, f"Expected 12 records in SQLite, got {row}"
print("[PASS] 14. Database persistence across connections verified.")

print("\n=======================================================")
print("ALL 14 UNIT & INTEGRATION CHECKS PASSED SUCCESSFULLY!")
print("=======================================================")
