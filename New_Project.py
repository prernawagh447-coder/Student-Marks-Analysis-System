"""
Student Marks Analysis System
Main Application File: app.py
MCA College Mini Project
Technology Stack: Python, Streamlit, Pandas, SQLite, Plotly, Matplotlib, ReportLab
"""

from pathlib import Path
import io
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt

# Project modules
from calculations import (
    SUBJECTS,
    SUBJECT_KEYS,
    SUBJECT_MAP,
    PASS_MARKS,
    TOTAL_MAX_MARKS,
    enrich_results,
    calculate_student_metrics
)
from database import (
    init_db,
    fetch_students,
    get_student_by_roll,
    seed_sample_students,
    clear_all_students,
    delete_student,
    DB_PATH
)
from student_management import render_student_management_view
from import_export import render_bulk_import_view, export_dataframe_to_excel
from reports import generate_marksheet_pdf, generate_full_report_pdf

# Set page configuration
st.set_page_config(
    page_title="Student Marks Analysis System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
init_db()

# Custom Modern CSS
CUSTOM_CSS = """
<style>
    /* Main container and font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Top Header Banner */
    .app-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 50%, #3B82F6 100%);
        color: white;
        padding: 24px 30px;
        border-radius: 12px;
        margin-bottom: 24px;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.15);
    }
    
    .app-header h1 {
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.5px;
        color: #FFFFFF !important;
    }
    
    .app-header p {
        margin: 6px 0 0 0;
        font-size: 0.95rem;
        opacity: 0.9;
        color: #E0E7FF !important;
    }

    /* Metric Cards */
    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.08);
    }
    
    .metric-label {
        color: #64748B;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }
    
    .metric-value {
        color: #0F172A;
        font-size: 1.6rem;
        font-weight: 700;
    }
    
    .metric-sub {
        color: #10B981;
        font-size: 0.8rem;
        font-weight: 500;
        margin-top: 4px;
    }

    /* Status Badges */
    .badge-pass {
        background-color: #DCFCE7;
        color: #15803D;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        display: inline-block;
    }
    
    .badge-fail {
        background-color: #FEE2E2;
        color: #B91C1C;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        display: inline-block;
    }
    
    .grade-badge {
        background-color: #EFF6FF;
        color: #1D4ED8;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 6px;
        border: 1px solid #BFDBFE;
    }

    /* Marksheet Card Container */
    .marksheet-box {
        background: #FFFFFF;
        border: 2px solid #1E3A8A;
        border-radius: 12px;
        padding: 32px 36px;
        margin-top: 15px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06);
    }

    /* Section Cards */
    .card-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 20px 24px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
    }

    /* Sidebar Styling */
    .sidebar-brand {
        text-align: center;
        padding: 12px 0 16px 0;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 16px;
    }
    
    .sidebar-brand h3 {
        margin: 8px 0 2px 0;
        color: #1E3A8A;
        font-size: 1.15rem;
        font-weight: 700;
    }
    
    .sidebar-brand p {
        margin: 0;
        color: #64748B;
        font-size: 0.8rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# Sidebar Brand & Navigation
with st.sidebar:
    logo_path = Path(__file__).resolve().parent / "assets" / "logo.png"
    if logo_path.exists():
        st.image(str(logo_path), width=75)

    st.markdown("""
        <div class="sidebar-brand">
            <h3>Student Marks Analysis</h3>
            <p>Department of Computer Applications<br/>Master of Computer Applications (MCA)</p>
        </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation Menu",
        [
            "📊 Dashboard",
            "👨‍🎓 Student Management",
            "📋 Student Records",
            "📥 Bulk Import",
            "📈 Analysis & Reports",
            "🪪 Individual Marksheet",
            "⚙️ Settings & Tools"
        ],
        index=0
    )

    st.divider()

    # System Status & Info in Sidebar
    raw_df_sidebar = fetch_students()
    st.markdown(f"**Database Status:** `Connected (SQLite)`")
    st.markdown(f"**Total Records:** `{len(raw_df_sidebar)} students`")

    if len(raw_df_sidebar) == 0:
        if st.button("⚡ Load Sample Records", type="secondary", use_container_width=True):
            seed_sample_students()
            st.success("Loaded 12 sample students!")
            st.rerun()

    st.divider()
    st.caption("MCA Mini Project • Python + Streamlit + SQLite")


# Common data retrieval and calculations
raw_df = fetch_students()
df = enrich_results(raw_df)


# -------------------------------------------------------------
# 1. DASHBOARD OVERVIEW
# -------------------------------------------------------------
if page == "📊 Dashboard":
    st.markdown("""
        <div class="app-header">
            <h1>Academic Performance Dashboard</h1>
            <p>Real-time analytics, pass/fail ratios, grade distributions, and student achievements</p>
        </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.info("ℹ️ No student records found in the database. You can start by adding a student or loading sample test records.")
        col_s1, col_s2, _ = st.columns([1, 1, 2])
        with col_s1:
            if st.button("➕ Add Student Now", type="primary", use_container_width=True):
                st.session_state["nav_to_add"] = True
                st.rerun()
        with col_s2:
            if st.button("⚡ Load 12 Sample MCA Records", type="secondary", use_container_width=True):
                seed_sample_students()
                st.success("Sample data populated successfully!")
                st.rerun()
    else:
        # Dynamic Calculations
        total_students = len(df)
        passed_students = int((df["Result"] == "Pass").sum())
        failed_students = int((df["Result"] == "Fail").sum())
        pass_percentage = (passed_students / total_students * 100.0) if total_students > 0 else 0.0
        avg_percentage = float(df["Percentage"].mean())
        highest_percentage = float(df["Percentage"].max())
        lowest_percentage = float(df["Percentage"].min())

        # Top Metric Cards (Row 1)
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Total Students</div>
                    <div class="metric-value">{total_students}</div>
                    <div class="metric-sub" style="color: #64748B;">Enrolled in MCA</div>
                </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Passed Students</div>
                    <div class="metric-value" style="color: #15803D;">{passed_students}</div>
                    <div class="metric-sub" style="color: #15803D;">{pass_percentage:.1f}% Pass Rate</div>
                </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Failed Students</div>
                    <div class="metric-value" style="color: #B91C1C;">{failed_students}</div>
                    <div class="metric-sub" style="color: #B91C1C;">{(100.0 - pass_percentage):.1f}% Needs Attention</div>
                </div>
            """, unsafe_allow_html=True)
        with m4:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Average Score</div>
                    <div class="metric-value" style="color: #2563EB;">{avg_percentage:.2f}%</div>
                    <div class="metric-sub" style="color: #2563EB;">Class Mean</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Metric Cards (Row 2)
        sm1, sm2, sm3 = st.columns(3)
        with sm1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Highest Percentage</div>
                    <div class="metric-value" style="color: #059669;">{highest_percentage:.2f}%</div>
                    <div class="metric-sub" style="color: #059669;">Class Topper</div>
                </div>
            """, unsafe_allow_html=True)
        with sm2:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Lowest Percentage</div>
                    <div class="metric-value" style="color: #D97706;">{lowest_percentage:.2f}%</div>
                    <div class="metric-sub" style="color: #D97706;">Minimum Recorded</div>
                </div>
            """, unsafe_allow_html=True)
        with sm3:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Pass Percentage</div>
                    <div class="metric-value" style="color: #4F46E5;">{pass_percentage:.1f}%</div>
                    <div class="metric-sub" style="color: #4F46E5;">Criteria: ≥ 35 in all subjects</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

        # Charts Section
        col_c1, col_c2 = st.columns([1, 1])

        with col_c1:
            st.markdown("##### 🍩 Pass vs Fail Ratio")
            status_counts = df["Result"].value_counts().reset_index()
            status_counts.columns = ["Result", "Count"]

            fig_donut = px.pie(
                status_counts,
                names="Result",
                values="Count",
                hole=0.55,
                color="Result",
                color_discrete_map={"Pass": "#10B981", "Fail": "#EF4444"}
            )
            fig_donut.update_traces(textposition="inside", textinfo="percent+label")
            fig_donut.update_layout(
                margin=dict(t=10, b=10, l=10, r=10),
                height=300,
                showlegend=True
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        with col_c2:
            st.markdown("##### 📊 Subject-wise Average Marks")
            sub_avgs = [round(float(df[col].mean()), 2) for col in SUBJECT_KEYS]
            sub_df = pd.DataFrame({
                "Subject": [SUBJECT_MAP[k] for k in SUBJECT_KEYS],
                "Average Marks": sub_avgs
            })

            fig_bar = px.bar(
                sub_df,
                x="Subject",
                y="Average Marks",
                text="Average Marks",
                color="Average Marks",
                color_continuous_scale="Blues"
            )
            fig_bar.add_hline(
                y=PASS_MARKS,
                line_dash="dash",
                line_color="#DC2626",
                annotation_text=f"Pass Threshold ({PASS_MARKS})",
                annotation_position="bottom right"
            )
            fig_bar.update_layout(
                yaxis_range=[0, 105],
                height=300,
                margin=dict(t=10, b=10, l=10, r=10),
                coloraxis_showscale=False
            )
            fig_bar.update_traces(texttemplate="%{text:.1f}", textposition="outside")
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Tables Section
        col_t1, col_t2 = st.columns([1, 1])

        with col_t1:
            st.markdown("##### 🏆 Top 5 Performers (Leaderboard)")
            top_performers = df.sort_values(by=["Percentage", "Total"], ascending=[False, False]).head(5).copy()
            top_performers["Rank"] = range(1, len(top_performers) + 1)
            display_top = top_performers[["Rank", "roll_no", "name", "class_name", "Percentage", "Grade", "Result"]].rename(columns={
                "roll_no": "Roll Number",
                "name": "Student Name",
                "class_name": "Class"
            })
            st.dataframe(display_top, use_container_width=True, hide_index=True)

        with col_t2:
            st.markdown("##### 📋 Recent Student Records")
            recent_students = df.sort_values(by="created_at", ascending=False).head(5) if "created_at" in df.columns else df.head(5)
            display_recent = recent_students[["roll_no", "name", "Total", "Percentage", "Grade", "Result"]].rename(columns={
                "roll_no": "Roll Number",
                "name": "Student Name"
            })
            st.dataframe(display_recent, use_container_width=True, hide_index=True)


# -------------------------------------------------------------
# 2. STUDENT MANAGEMENT
# -------------------------------------------------------------
elif page == "👨‍🎓 Student Management":
    render_student_management_view()


# -------------------------------------------------------------
# 3. STUDENT RECORDS
# -------------------------------------------------------------
elif page == "📋 Student Records":
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">📋 Student Records & Directory</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                Search, filter, inspect, and export complete student academic profiles.
            </p>
        </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.info("ℹ️ No student records found. Add students from the **Student Management** module.")
    else:
        # Search & Filter Controls
        with st.expander("🔍 Search and Filter Options", expanded=True):
            fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 1])
            with fc1:
                search_query = st.text_input("Search by Roll Number or Name", placeholder="Type roll number or name...")
            with fc2:
                class_list = ["All Classes"] + sorted(df["class_name"].dropna().unique().tolist())
                selected_class = st.selectbox("Filter Class", class_list)
            with fc3:
                selected_result = st.selectbox("Pass / Fail", ["All", "Pass", "Fail"])
            with fc4:
                grades_list = ["All Grades", "A+", "A", "B+", "B", "C", "D", "F"]
                selected_grade = st.selectbox("Grade", grades_list)

            sc1, sc2 = st.columns([1, 1])
            with sc1:
                sort_option = st.selectbox(
                    "Sort Records By",
                    [
                        "Percentage (Highest First)",
                        "Percentage (Lowest First)",
                        "Roll Number (A-Z)",
                        "Student Name (A-Z)"
                    ]
                )

        # Apply Filters
        filtered = df.copy()

        if search_query.strip():
            q = search_query.strip().lower()
            filtered = filtered[
                filtered["roll_no"].str.lower().str.contains(q, na=False) |
                filtered["name"].str.lower().str.contains(q, na=False)
            ]

        if selected_class != "All Classes":
            filtered = filtered[filtered["class_name"] == selected_class]

        if selected_result != "All":
            filtered = filtered[filtered["Result"] == selected_result]

        if selected_grade != "All Grades":
            filtered = filtered[filtered["Grade"] == selected_grade]

        # Apply Sorting
        if sort_option == "Percentage (Highest First)":
            filtered = filtered.sort_values(by="Percentage", ascending=False)
        elif sort_option == "Percentage (Lowest First)":
            filtered = filtered.sort_values(by="Percentage", ascending=True)
        elif sort_option == "Roll Number (A-Z)":
            filtered = filtered.sort_values(by="roll_no", ascending=True)
        elif sort_option == "Student Name (A-Z)":
            filtered = filtered.sort_values(by="name", ascending=True)

        st.caption(f"Showing **{len(filtered)}** of **{len(df)}** student records")

        # Table Display
        display_df = filtered.rename(columns={
            "roll_no": "Roll Number",
            "name": "Student Name",
            "class_name": "Class",
            "semester": "Semester",
            "python": "Python",
            "dbms": "DBMS",
            "networks": "Computer Networks",
            "web_technology": "Web Tech",
            "software_engineering": "Software Eng"
        })

        cols_order = [
            "Roll Number", "Student Name", "Class", "Semester",
            "Python", "DBMS", "Computer Networks", "Web Tech", "Software Eng",
            "Total", "Percentage", "Grade", "Result"
        ]
        available_cols = [c for c in cols_order if c in display_df.columns]
        st.dataframe(display_df[available_cols], use_container_width=True, hide_index=True)

        # Export Buttons Row
        st.markdown("##### 📤 Export Current Records")
        exp_col1, exp_col2, _ = st.columns([1, 1, 2])

        with exp_col1:
            csv_data = display_df[available_cols].to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Export Displayed to CSV",
                data=csv_data,
                file_name="student_records_export.csv",
                mime="text/csv",
                use_container_width=True
            )

        with exp_col2:
            excel_data = export_dataframe_to_excel(display_df[available_cols], sheet_name="Students")
            st.download_button(
                label="📊 Export Displayed to Excel (.xlsx)",
                data=excel_data,
                file_name="student_records_export.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        # Single Student Inspector Card
        st.markdown("---")
        st.markdown("##### 🔍 Student Quick Detail Inspector")
        if not filtered.empty:
            sel_roll = st.selectbox(
                "Select a student from current list to inspect",
                filtered["roll_no"].tolist(),
                key="inspector_selector"
            )
            stud = get_student_by_roll(sel_roll)
            if stud:
                m_info = calculate_student_metrics(
                    float(stud["python"]), float(stud["dbms"]),
                    float(stud["networks"]), float(stud["web_technology"]),
                    float(stud["software_engineering"])
                )

                ic1, ic2, ic3, ic4 = st.columns(4)
                ic1.metric("Student Name", stud["name"])
                ic2.metric("Total Marks", f"{m_info['total']:.0f} / 500")
                ic3.metric("Percentage", f"{m_info['percentage']:.2f}%")
                ic4.metric("Status / Grade", f"{m_info['result']} ({m_info['grade']})")


# -------------------------------------------------------------
# 4. BULK IMPORT
# -------------------------------------------------------------
elif page == "📥 Bulk Import":
    render_bulk_import_view()


# -------------------------------------------------------------
# 5. ANALYSIS & REPORTS
# -------------------------------------------------------------
elif page == "📈 Analysis & Reports":
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">📈 Academic Performance Analysis & Reports</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                In-depth analytics, subject evaluations, distribution curves, and official PDF reporting.
            </p>
        </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.info("ℹ️ No records available for analysis. Please add or import student data first.")
    else:
        # Subject Performance Detailed Table
        st.markdown("#### 1. Subject-wise Performance Breakdown")
        sub_metrics = []
        for name, key in zip(SUBJECTS, SUBJECT_KEYS):
            series = pd.to_numeric(df[key], errors="coerce").fillna(0)
            avg_m = series.mean()
            max_m = series.max()
            min_m = series.min()
            pass_ct = series.ge(PASS_MARKS).sum()
            pass_rt = (pass_ct / len(series) * 100.0) if len(series) > 0 else 0.0

            sub_metrics.append({
                "Subject": name,
                "Average Marks": round(avg_m, 2),
                "Highest Marks": round(max_m, 1),
                "Lowest Marks": round(min_m, 1),
                "Students Passed": int(pass_ct),
                "Pass Rate (%)": round(pass_rt, 1)
            })

        sub_metrics_df = pd.DataFrame(sub_metrics)
        st.dataframe(sub_metrics_df, use_container_width=True, hide_index=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Visualization Row 1
        v1, v2 = st.columns(2)

        with v1:
            st.markdown("##### 📊 Subject Averages vs Benchmarks")
            fig_sub = go.Figure()
            fig_sub.add_trace(go.Bar(
                x=sub_metrics_df["Subject"],
                y=sub_metrics_df["Average Marks"],
                text=sub_metrics_df["Average Marks"],
                textposition="auto",
                marker_color="#3B82F6",
                name="Average Marks"
            ))
            fig_sub.add_hline(
                y=PASS_MARKS,
                line_dash="dash",
                line_color="#EF4444",
                annotation_text=f"Minimum Pass ({PASS_MARKS})",
                annotation_position="bottom right"
            )
            fig_sub.add_hline(
                y=75,
                line_dash="dot",
                line_color="#10B981",
                annotation_text="Distinction (75)",
                annotation_position="top right"
            )
            fig_sub.update_layout(yaxis_range=[0, 105], height=340, margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_sub, use_container_width=True)

        with v2:
            st.markdown("##### 🏅 Grade Distribution")
            grade_order = ["A+", "A", "B+", "B", "C", "D", "F"]
            grade_counts = df["Grade"].value_counts().reindex(grade_order, fill_value=0).reset_index()
            grade_counts.columns = ["Grade", "Students"]

            fig_grades = px.bar(
                grade_counts,
                x="Grade",
                y="Students",
                text="Students",
                color="Grade",
                color_discrete_map={
                    "A+": "#10B981", "A": "#34D399", "B+": "#3B82F6",
                    "B": "#60A5FA", "C": "#F59E0B", "D": "#FBBF24", "F": "#EF4444"
                }
            )
            fig_grades.update_traces(textposition="outside")
            fig_grades.update_layout(height=340, margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
            st.plotly_chart(fig_grades, use_container_width=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Visualization Row 2: Student-wise Percentage Comparison
        st.markdown("##### 📈 Student-wise Percentage Comparison")
        sorted_students = df.sort_values(by="Percentage", ascending=False)
        fig_stud = px.bar(
            sorted_students,
            x="name",
            y="Percentage",
            color="Result",
            color_discrete_map={"Pass": "#2563EB", "Fail": "#EF4444"},
            hover_data=["roll_no", "Grade", "Total"],
            labels={"name": "Student Name", "Percentage": "Score (%)"}
        )
        fig_stud.add_hline(
            y=PASS_MARKS,
            line_dash="dash",
            line_color="#EF4444",
            annotation_text=f"Pass Threshold ({PASS_MARKS}%)"
        )
        fig_stud.update_layout(height=380, xaxis_tickangle=-45, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_stud, use_container_width=True)

        # Top 5 and Bottom 5 Students
        st.markdown("---")
        st.markdown("#### 2. Comparative Rankings")
        rc1, rc2 = st.columns(2)

        with rc1:
            st.markdown("##### 🌟 Top 5 Highest Performing Students")
            top_5 = df.sort_values(by="Percentage", ascending=False).head(5)
            st.dataframe(
                top_5[["roll_no", "name", "Total", "Percentage", "Grade", "Result"]].rename(columns={
                    "roll_no": "Roll Number", "name": "Name"
                }),
                use_container_width=True,
                hide_index=True
            )

        with rc2:
            st.markdown("##### ⚠️ Lowest Performing Students (Academic Support Needed)")
            bottom_5 = df.sort_values(by="Percentage", ascending=True).head(5)
            st.dataframe(
                bottom_5[["roll_no", "name", "Total", "Percentage", "Grade", "Result"]].rename(columns={
                    "roll_no": "Roll Number", "name": "Name"
                }),
                use_container_width=True,
                hide_index=True
            )

        # Download Official Reports Section
        st.markdown("---")
        st.markdown("#### 3. Download Official Academic Class Reports")

        dr1, dr2, dr3 = st.columns(3)

        with dr1:
            pdf_class_report = generate_full_report_pdf(df)
            st.download_button(
                label="📄 Download Official PDF Report",
                data=pdf_class_report,
                file_name="master_academic_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        with dr2:
            excel_report = export_dataframe_to_excel(df, sheet_name="Master_Analysis")
            st.download_button(
                label="📊 Download Excel Summary (.xlsx)",
                data=excel_report,
                file_name="master_academic_analysis.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with dr3:
            csv_report = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📋 Download CSV Summary (.csv)",
                data=csv_report,
                file_name="master_academic_analysis.csv",
                mime="text/csv",
                use_container_width=True
            )


# -------------------------------------------------------------
# 6. INDIVIDUAL MARKSHEET
# -------------------------------------------------------------
elif page == "🪪 Individual Marksheet":
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">🪪 Student Marksheet Generator</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                Generate official academic transcript cards and downloadable printable PDF marksheets.
            </p>
        </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.info("ℹ️ No students in the database. Please add a student first.")
    else:
        # Selector
        roll_options = df["roll_no"].tolist()
        student_label_map = {
            r["roll_no"]: f"{r['roll_no']} - {r['name']} ({r['class_name']})"
            for _, r in df.iterrows()
        }

        col_ms1, col_ms2 = st.columns([2, 1])
        with col_ms1:
            selected_marksheet_roll = st.selectbox(
                "Select Student by Roll Number or Name",
                options=roll_options,
                format_func=lambda x: student_label_map.get(x, x),
                key="marksheet_selector"
            )

        student_data = get_student_by_roll(selected_marksheet_roll)

        if student_data:
            m = calculate_student_metrics(
                float(student_data["python"]),
                float(student_data["dbms"]),
                float(student_data["networks"]),
                float(student_data["web_technology"]),
                float(student_data["software_engineering"])
            )

            # Generate PDF Marksheet Buffer
            pdf_bytes = generate_marksheet_pdf(student_data)

            with col_ms2:
                st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                st.download_button(
                    label="📥 Download PDF Marksheet",
                    data=pdf_bytes,
                    file_name=f"Marksheet_{student_data['roll_no']}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

            # Modern On-Screen Marksheet Card
            status_color = "#15803D" if m["result"] == "Pass" else "#B91C1C"
            status_bg = "#DCFCE7" if m["result"] == "Pass" else "#FEE2E2"

            st.markdown(f"""
                <div class="marksheet-box">
                    <div style="text-align: center; border-bottom: 2px solid #1E3A8A; padding-bottom: 16px; margin-bottom: 20px;">
                        <h2 style="color: #1E3A8A; margin: 0; font-size: 1.5rem; font-weight: 700;">NATIONAL INSTITUTE OF TECHNOLOGY & ADVANCED STUDIES</h2>
                        <h4 style="color: #475569; margin: 5px 0 0 0; font-weight: 600;">DEPARTMENT OF COMPUTER APPLICATIONS</h4>
                        <p style="color: #64748B; margin: 4px 0 0 0; font-size: 0.9rem;">MASTER OF COMPUTER APPLICATIONS (MCA DEGREE PROGRAM)</p>
                        <h3 style="color: #0F172A; margin: 12px 0 0 0; font-size: 1.2rem; text-decoration: underline;">OFFICIAL STATEMENT OF MARKS</h3>
                    </div>

                    <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px 20px; margin-bottom: 24px;">
                        <div style="display: flex; justify-content: space-between; flex-wrap: wrap;">
                            <div style="min-width: 240px; margin-bottom: 8px;">
                                <span style="color: #64748B; font-size: 0.85rem;">Roll Number:</span><br/>
                                <strong style="font-size: 1.1rem; color: #1E293B;">{student_data['roll_no']}</strong>
                            </div>
                            <div style="min-width: 240px; margin-bottom: 8px;">
                                <span style="color: #64748B; font-size: 0.85rem;">Student Name:</span><br/>
                                <strong style="font-size: 1.1rem; color: #1E293B;">{student_data['name']}</strong>
                            </div>
                            <div style="min-width: 180px; margin-bottom: 8px;">
                                <span style="color: #64748B; font-size: 0.85rem;">Program / Class:</span><br/>
                                <strong style="font-size: 1.0rem; color: #1E293B;">{student_data['class_name']}</strong>
                            </div>
                            <div style="min-width: 140px; margin-bottom: 8px;">
                                <span style="color: #64748B; font-size: 0.85rem;">Semester:</span><br/>
                                <strong style="font-size: 1.0rem; color: #1E293B;">{student_data.get('semester', 'Semester 1')}</strong>
                            </div>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # Subjects Marksheet Table
            sub_codes = ["MCA101", "MCA102", "MCA103", "MCA104", "MCA105"]
            marksheet_rows = []
            for code, name, key in zip(sub_codes, SUBJECTS, SUBJECT_KEYS):
                score = float(student_data[key])
                sub_res = "PASS" if score >= PASS_MARKS else "FAIL"
                marksheet_rows.append({
                    "Course Code": code,
                    "Course Name": name,
                    "Max Marks": 100,
                    "Min Pass Marks": PASS_MARKS,
                    "Marks Obtained": f"{score:.1f}",
                    "Status": sub_res
                })

            st.table(pd.DataFrame(marksheet_rows))

            # Summary Footer
            sc1, sc2, sc3, sc4 = st.columns(4)
            sc1.metric("Grand Total", f"{m['total']:.0f} / {TOTAL_MAX_MARKS}")
            sc2.metric("Overall Percentage", f"{m['percentage']:.2f}%")
            sc3.metric("Letter Grade", m["grade"])
            sc4.metric("Final Result", m["result"])

            st.markdown(f"""
                <div style="background: {status_bg}; border: 1px solid {status_color}; border-radius: 8px; padding: 12px 18px; margin-top: 15px;">
                    <strong style="color: {status_color}; font-size: 1.05rem;">Performance Assessment:</strong>
                    <span style="color: {status_color}; margin-left: 8px; font-weight: 600;">{m['remark']}</span>
                </div>
            """, unsafe_allow_html=True)


# -------------------------------------------------------------
# 7. SETTINGS & DATA TOOLS
# -------------------------------------------------------------
elif page == "⚙️ Settings & Tools":
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">⚙️ System Settings & Data Tools</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                Database configuration, sample dataset utilities, and academic evaluation standards.
            </p>
        </div>
    """, unsafe_allow_html=True)

    c_info1, c_info2 = st.columns(2)

    with c_info1:
        st.markdown("#### 🗄️ Database Information")
        st.markdown(f"- **Database Engine:** SQLite 3")
        st.markdown(f"- **Database File:** `{DB_PATH}`")
        st.markdown(f"- **File Exists:** `{'Yes' if DB_PATH.exists() else 'No'}`")
        st.markdown(f"- **Total Records Stored:** `{len(df)} students`")
        if DB_PATH.exists():
            st.markdown(f"- **File Size:** `{DB_PATH.stat().st_size} bytes`")

        st.markdown("---")
        st.markdown("#### ⚡ Sample Data Utility")
        st.caption("Load realistic test student records across varied grade bands (Distinction, First Class, Pass, and Fail).")
        if st.button("📥 Load 12 Sample Student Records", type="primary"):
            inserted_count, msg = seed_sample_students()
            st.success(f"✅ {msg}")
            st.rerun()

    with c_info2:
        st.markdown("#### 📐 Academic Grading Reference")
        grading_rules = pd.DataFrame([
            {"Percentage Range": "90% and above", "Grade": "A+", "Standard": "Outstanding / High Distinction"},
            {"Percentage Range": "80% – 89.99%", "Grade": "A", "Standard": "Excellent / Distinction"},
            {"Percentage Range": "70% – 79.99%", "Grade": "B+", "Standard": "Very Good / First Class"},
            {"Percentage Range": "60% – 69.99%", "Grade": "B", "Standard": "Good / High Second Class"},
            {"Percentage Range": "50% – 59.99%", "Grade": "C", "Standard": "Satisfactory / Second Class"},
            {"Percentage Range": "35% – 49.99%", "Grade": "D", "Standard": "Pass / Third Class"},
            {"Percentage Range": "Below 35% or any subject < 35", "Grade": "F", "Standard": "Fail (Arrear / Supplementary)"},
        ])
        st.dataframe(grading_rules, use_container_width=True, hide_index=True)
        st.caption("Passing criteria: Minimum 35 marks in each individual subject.")

    st.markdown("---")
    st.markdown("#### ⚠️ Reset Database (Testing Only)")
    st.warning("This action permanently clears all student records from the database. Use only when preparing a fresh evaluation.")

    confirm_clear = st.checkbox("Yes, I want to clear all records from the database for testing.", key="cb_clear_db")
    if st.button("🗑️ Clear Entire Database", type="secondary", disabled=not confirm_clear):
        success, msg = clear_all_students()
        if success:
            st.success("✅ Database cleared successfully.")
            st.rerun()
        else:
            st.error(f"❌ {msg}")

