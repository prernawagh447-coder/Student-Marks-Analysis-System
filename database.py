"""
Student Marks Analysis System
Module: database.py
Handles SQLite database connection, table initialization, schema migration,
and safe parameterized CRUD operations.
"""

import sqlite3
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
import pandas as pd

# Directory setup
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

# Primary database path
DB_PATH = DB_DIR / "students.db"

# Legacy root path fallback check
ROOT_DB_PATH = BASE_DIR / "students.db"
if ROOT_DB_PATH.exists() and not DB_PATH.exists():
    try:
        import shutil
        shutil.copy2(ROOT_DB_PATH, DB_PATH)
    except Exception:
        DB_PATH = ROOT_DB_PATH


def get_connection() -> sqlite3.Connection:
    """
    Establish and return a connection to the SQLite database.
    """
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """
    Initialize SQLite database tables and execute migrations if needed.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                roll_no TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                semester TEXT DEFAULT 'Semester 1',
                python REAL NOT NULL,
                dbms REAL NOT NULL,
                networks REAL NOT NULL,
                web_technology REAL NOT NULL,
                software_engineering REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check existing table columns for migration
        cursor.execute("PRAGMA table_info(students)")
        existing_columns = [col[1] for col in cursor.fetchall()]
        if "semester" not in existing_columns:
            cursor.execute("ALTER TABLE students ADD COLUMN semester TEXT DEFAULT 'Semester 1'")

        conn.commit()


def roll_number_exists(roll_no: str) -> bool:
    """
    Checks if a roll number already exists in the database.
    """
    clean_roll = str(roll_no).strip()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM students WHERE LOWER(roll_no) = LOWER(?)", (clean_roll,))
        return cursor.fetchone() is not None


def add_student(
    roll_no: str,
    name: str,
    class_name: str,
    semester: str,
    python: float,
    dbms: float,
    networks: float,
    web_tech: float,
    soft_eng: float
) -> Tuple[bool, str]:
    """
    Insert a new student record into the database.
    """
    clean_roll = str(roll_no).strip().upper()
    clean_name = str(name).strip()
    clean_class = str(class_name).strip()
    clean_sem = str(semester).strip()

    if not clean_roll or not clean_name or not clean_class:
        return False, "Roll Number, Student Name, and Class are required."

    # Validate marks range
    marks = [python, dbms, networks, web_tech, soft_eng]
    for m in marks:
        if m < 0.0 or m > 100.0:
            return False, "Marks must be between 0 and 100 for all subjects."

    if roll_number_exists(clean_roll):
        return False, f"Roll Number '{clean_roll}' already exists in the database."

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO students
                (roll_no, name, class_name, semester, python, dbms, networks, web_technology, software_engineering)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                clean_roll,
                clean_name,
                clean_class,
                clean_sem,
                round(float(python), 2),
                round(float(dbms), 2),
                round(float(networks), 2),
                round(float(web_tech), 2),
                round(float(soft_eng), 2)
            ))
            conn.commit()
        return True, f"Student '{clean_name}' (Roll No: {clean_roll}) added successfully."
    except sqlite3.IntegrityError:
        return False, f"Database integrity error: Roll Number '{clean_roll}' already exists."
    except Exception as e:
        return False, f"Error saving student: {str(e)}"


def update_student(
    roll_no: str,
    name: str,
    class_name: str,
    semester: str,
    python: float,
    dbms: float,
    networks: float,
    web_tech: float,
    soft_eng: float
) -> Tuple[bool, str]:
    """
    Update an existing student record.
    """
    clean_roll = str(roll_no).strip().upper()
    clean_name = str(name).strip()
    clean_class = str(class_name).strip()
    clean_sem = str(semester).strip()

    if not clean_roll or not clean_name or not clean_class:
        return False, "Roll Number, Student Name, and Class are required."

    marks = [python, dbms, networks, web_tech, soft_eng]
    for m in marks:
        if m < 0.0 or m > 100.0:
            return False, "Marks must be between 0 and 100."

    if not roll_number_exists(clean_roll):
        return False, f"Student with Roll Number '{clean_roll}' does not exist."

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE students
                SET name = ?,
                    class_name = ?,
                    semester = ?,
                    python = ?,
                    dbms = ?,
                    networks = ?,
                    web_technology = ?,
                    software_engineering = ?
                WHERE UPPER(roll_no) = ?
            """, (
                clean_name,
                clean_class,
                clean_sem,
                round(float(python), 2),
                round(float(dbms), 2),
                round(float(networks), 2),
                round(float(web_tech), 2),
                round(float(soft_eng), 2),
                clean_roll
            ))
            conn.commit()
        return True, f"Student '{clean_roll}' record updated successfully."
    except Exception as e:
        return False, f"Failed to update record: {str(e)}"


def delete_student(roll_no: str) -> Tuple[bool, str]:
    """
    Delete a student record by roll number.
    """
    clean_roll = str(roll_no).strip().upper()
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE UPPER(roll_no) = ?", (clean_roll,))
            deleted = cursor.rowcount
            conn.commit()
        if deleted > 0:
            return True, f"Student record '{clean_roll}' permanently deleted."
        return False, f"No record found for Roll Number '{clean_roll}'."
    except Exception as e:
        return False, f"Error deleting student: {str(e)}"


def get_student_by_roll(roll_no: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve single student record as a dictionary.
    """
    clean_roll = str(roll_no).strip().upper()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE UPPER(roll_no) = ?", (clean_roll,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None


def fetch_students() -> pd.DataFrame:
    """
    Fetch all student records as a Pandas DataFrame sorted by Roll Number.
    """
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT roll_no, name, class_name, semester, python, dbms, networks, web_technology, software_engineering, created_at FROM students ORDER BY roll_no ASC",
            conn
        )
    return df


def clear_all_students() -> Tuple[bool, str]:
    """
    Deletes all student records from the database (for testing reset only).
    """
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students")
            conn.commit()
        return True, "All student records cleared from the database."
    except Exception as e:
        return False, f"Error clearing database: {str(e)}"


def seed_sample_students() -> Tuple[int, str]:
    """
    Seeds a representative set of 12 realistic MCA students with varied performance,
    including toppers, average students, distinction holders, and border/fail cases.
    """
    sample_data = [
        ("MCA001", "Aarav Patil", "MCA I Semester", "Semester 1", 80.0, 75.0, 82.0, 79.0, 88.0),
        ("MCA002", "Riya Shah", "MCA I Semester", "Semester 1", 72.0, 78.0, 85.0, 68.0, 74.0),
        ("MCA003", "Om Joshi", "MCA I Semester", "Semester 1", 58.0, 32.0, 65.0, 70.0, 65.0),
        ("MCA004", "Ananya Sharma", "MCA I Semester", "Semester 1", 92.0, 95.0, 89.0, 94.0, 96.0),
        ("MCA005", "Rohan Verma", "MCA I Semester", "Semester 1", 64.0, 68.0, 72.0, 60.0, 66.0),
        ("MCA006", "Pooja Kulkarni", "MCA I Semester", "Semester 1", 88.0, 84.0, 90.0, 86.0, 91.0),
        ("MCA007", "Kunal Deshmukh", "MCA I Semester", "Semester 1", 45.0, 48.0, 52.0, 40.0, 50.0),
        ("MCA008", "Sneha Iyer", "MCA I Semester", "Semester 1", 95.0, 91.0, 94.0, 93.0, 98.0),
        ("MCA009", "Vikram Rathore", "MCA I Semester", "Semester 1", 55.0, 62.0, 58.0, 28.0, 64.0),
        ("MCA010", "Neha Mehta", "MCA I Semester", "Semester 1", 76.0, 80.0, 79.0, 83.0, 81.0),
        ("MCA011", "Aditya Nair", "MCA I Semester", "Semester 1", 85.0, 88.0, 82.0, 89.0, 87.0),
        ("MCA012", "Priya Sen", "MCA I Semester", "Semester 1", 62.0, 65.0, 70.0, 68.0, 64.0),
    ]

    inserted = 0
    with get_connection() as conn:
        cursor = conn.cursor()
        for rec in sample_data:
            cursor.execute("SELECT 1 FROM students WHERE UPPER(roll_no) = UPPER(?)", (rec[0],))
            if cursor.fetchone() is None:
                cursor.execute("""
                    INSERT INTO students
                    (roll_no, name, class_name, semester, python, dbms, networks, web_technology, software_engineering)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, rec)
                inserted += 1
        conn.commit()

    return inserted, f"Successfully loaded {inserted} sample student records."

