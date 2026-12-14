# Student Marks Analysis System (MCA Mini Project)

Features:
- Add, update, and delete student details and marks for five MCA subjects
- Save records in a persistent local SQLite database (database/students.db)
- Automatically calculate total (out of 500), percentage, grade, and Pass/Fail
- Pass criteria: Minimum 35 marks in each subject (fails any subject -> Result = Fail, Grade = F)
- Dashboard with KPIs, pass/fail ratio, subject averages, and leaderboard
- Master student records directory with search, filter, and sorting
- Bulk import from CSV and Excel (.xlsx) with pre-validation and audit
- Analysis and reports section with Plotly visualizations
- Downloadable official PDF marksheet and comprehensive class reports (ReportLab)
- Export to CSV and Excel

Run on Windows:
1. Open Command Prompt in this folder.
2. Run:
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   streamlit run app.py
3. Open http://localhost:8501 in your browser.

