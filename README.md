# Student Marks Analysis System (MCA Mini Project)

A professional, modern, and fully functional Academic Management & Performance Analytics application developed using **Python, Streamlit, Pandas, SQLite, Plotly, and ReportLab**.

Designed specifically for **Master of Computer Applications (MCA)** mini project submission and practical viva demonstration.

---

## 🌟 Key Features

1. **Academic Performance Dashboard**:
   - Dynamic KPIs: Total Students, Passed, Failed, Pass Percentage, Overall Class Average, Highest Percentage, Lowest Percentage.
   - Interactive Visualizations: Pass/Fail Donut Chart, Subject-wise Average Marks vs. Pass Thresholds, and Grade Distribution Breakdown.
   - Leaderboard highlighting Top 5 Performers and Recent Submissions.

2. **Complete Student Management (CRUD)**:
   - **Add Student**: Input Roll Number, Student Name, Class, Semester, and Marks across 5 MCA subjects (0–100 scale).
   - **Live Calculation Preview**: Real-time evaluation of Total (out of 500), Percentage, Assigned Grade, and Pass/Fail status before saving.
   - **Edit / Update Records**: Search by Roll Number or Name, modify scores or details, and update the database with validation.
   - **Delete Records**: Safe deletion workflow with explicit confirmation checkboxes.
   - Input validation: Prevents duplicate roll numbers, validates marks within 0–100, and ensures required fields are filled.

3. **Academic Grading Logic**:
   - **5 MCA Core Subjects**:
     - Python Programming
     - Database Management (DBMS)
     - Computer Networks
     - Web Technology
     - Software Engineering
   - **Passing Rule**: Strictly minimum **35 marks in each individual subject** out of 100.
   - **Fail Override**: If a student scores below 35 in *any* subject, the overall result is **Fail** and grade is **F**.
   - **Grade Scale (when passed in all subjects)**:
     - **A+** : 90.0% and above
     - **A**  : 80.0% – 89.99%
     - **B+** : 70.0% – 79.99%
     - **B**  : 60.0% – 69.99%
     - **C**  : 50.0% – 59.99%
     - **D**  : 35.0% – 49.99%
     - **F**  : Below 35.0%

4. **Student Records Directory**:
   - Master data table with full subject breakdown, aggregate marks, percentages, grades, and statuses.
   - Multi-criteria filtering: Search by Name/Roll No, Filter by Class, Filter by Pass/Fail, Filter by Grade.
   - Sorting by Percentage (High-to-Low / Low-to-High), Roll Number, or Student Name.
   - **One-click Export**: Export current/filtered records to **CSV** or styled **Excel (.xlsx)**.
   - Detailed Single Student Inspector tool.

5. **Bulk Student Import (CSV & Excel)**:
   - Upload either `.csv` or `.xlsx` files with multiple student records.
   - Downloadable Sample CSV and Excel templates provided directly in the interface.
   - Pre-import validation engine checks missing columns, out-of-range marks, duplicate roll numbers in file, and duplicate roll numbers already existing in the SQLite database.
   - Pre-import audit preview table with colored status badges.

6. **Academic Analysis & Reports**:
   - Subject-wise statistical breakdown: Mean, Maximum, Minimum, and Passing Rate (%) per subject.
   - Student-wise Percentage comparison bar chart.
   - Comparative rankings: Top 5 Performers vs. Lowest Performing Students needing academic intervention.
   - **Official Report Downloads**:
     - Comprehensive Academic Class Performance Report in **PDF** (generated using ReportLab).
     - Master Analysis in Excel (`.xlsx`) and CSV (`.csv`).

7. **Individual Marksheet & PDF Generator**:
   - Search student by Roll Number or Name.
   - University / Department branded on-screen Marksheet Transcript.
   - Downloadable official **PDF Marksheet** generated using ReportLab, formatted with college headers, subject codes (`MCA101`–`MCA105`), maximum marks, passing marks, obtained marks, remarks, grading legend, and signature blocks.

8. **SQLite Database Architecture**:
   - Database file stored at `database/students.db`.
   - Automatic table initialization and automatic migration.
   - Secure parameterized SQL queries preventing SQL injection.
   - Persistent storage across application restarts.
   - Built-in Sample Data Loader (seeds 12 realistic student records with varied grade profiles).
   - Safe Database Reset tool for testing.

---

## 📁 Project Directory Structure

```text
Student_Marks_Analysis_System/
│
├── app.py                      # Main Streamlit web application & dashboard UI
├── database.py                 # SQLite database operations & CRUD queries
├── calculations.py             # Academic calculation engine & grading logic
├── student_management.py       # Add, Edit, and Delete student interfaces
├── import_export.py            # Bulk CSV/Excel import and export workflows
├── reports.py                  # ReportLab PDF marksheet and report generators
├── requirements.txt            # Python dependencies
├── README.md                   # Comprehensive documentation & setup guide
│
├── assets/
│   └── logo.png                # Academic institutional emblem
│
├── database/
│   └── students.db             # Persistent SQLite database
│
└── sample_data/
    ├── sample_students.csv     # Sample CSV dataset for testing import
    └── sample_students.xlsx    # Sample Excel dataset for testing import
```

---

## 💻 Installation & Setup Guide (Windows CMD / VS Code)

### Prerequisites
- Windows 10 or 11
- Python 3.10 or newer (ensure **"Add Python to PATH"** was checked during installation)
- Visual Studio Code (optional, but recommended)

### Step-by-Step Instructions

#### 1. Open Command Prompt in the Project Folder
Open Windows File Explorer, navigate into the project folder, click the address bar, type `cmd`, and press **Enter**.

Alternatively, in VS Code, open the project folder and open the integrated terminal (`Ctrl + ~`).

#### 2. Create and Activate a Python Virtual Environment
```cmd
python -m venv .venv
.venv\Scripts\activate
```
*(When activated, `(.venv)` will appear at the start of your command line.)*

#### 3. Upgrade pip and Install Dependencies
```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

#### 4. Run the Application
```cmd
streamlit run app.py
```

Streamlit will start the local development server and display:
```text
  Local URL: http://localhost:8501
  Network URL: http://...
```
A browser tab will automatically open at `http://localhost:8501`.

---

## 🧪 Testing with Verification Example

To verify the grading engine against the project specification:
1. Open the **👨‍🎓 Student Management** tab.
2. Enter:
   - Roll Number: `MCA001`
   - Student Name: `Aarav Patil`
   - Class / Semester: `MCA I Semester` / `Semester 1`
   - Python: `80`
   - DBMS: `75`
   - Computer Networks: `82`
   - Web Technology: `79`
   - Software Engineering: `88`
3. Click **Save Student Record**.
4. Expected Results:
   - **Total Marks**: `404 / 500`
   - **Percentage**: `80.80%`
   - **Assigned Grade**: `A`
   - **Status**: `Pass`
   - **Performance Remark**: `Passed with Distinction`
5. Navigate to **🪪 Individual Marksheet**, select `MCA001`, and click **Download PDF Marksheet** to inspect the generated official PDF transcript.

---

## 📚 Viva Questions & Project Architecture Highlights

1. **Why SQLite for this project?**
   - SQLite is serverless, zero-configuration, and stores the entire database in a single file (`database/students.db`), making it ideal for desktop-deployable academic systems.
2. **How does the system prevent SQL injection?**
   - All SQL statements in `database.py` use parameterized queries (`?` placeholders) rather than raw string formatting.
3. **What happens if a student fails one subject but scores 90% in total?**
   - The system adheres strictly to university regulations: minimum 35 marks in every subject is mandatory. Failing any single subject automatically classifies the student as `Fail` with grade `F`.
4. **How does the bulk import validate data?**
   - It validates column headers, checks data types, verifies numeric ranges (0–100), detects duplicate roll numbers in the file, and checks for existing duplicates in the SQLite database before inserting.
5. **How are PDF reports generated?**
   - Using ReportLab's `Platypus` layout framework with custom `TableStyle`, `ParagraphStyle`, and automated flowables.

