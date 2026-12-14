"""
Student Marks Analysis System
Module: student_management.py
Provides UI components and workflows for Adding, Editing, and Deleting student records
with input validation, duplicate checks, and live calculation preview.
"""

import streamlit as st
from calculations import (
    SUBJECTS,
    SUBJECT_KEYS,
    SUBJECT_MAP,
    PASS_MARKS,
    calculate_student_metrics
)
from database import (
    add_student,
    update_student,
    delete_student,
    get_student_by_roll,
    fetch_students,
    roll_number_exists
)


def render_student_management_view():
    """
    Renders the unified Student Management interface with tabs:
    1. Add New Student
    2. Edit / Update Student
    3. Delete Student Record
    """
    st.markdown("""
        <div style="margin-bottom: 20px;">
            <h2 style="margin: 0; color: #1E3A8A; font-weight: 700;">👨‍🎓 Student Management</h2>
            <p style="margin: 5px 0 0 0; color: #64748B; font-size: 0.95rem;">
                Add new student enrollments, modify academic scores, or remove records with validation.
            </p>
        </div>
    """, unsafe_allow_html=True)

    tab_add, tab_edit, tab_delete = st.tabs([
        "➕ Add New Student",
        "✏️ Edit / Update Record",
        "🗑️ Delete Student Record"
    ])

    # ---------------- TAB 1: ADD NEW STUDENT ----------------
    with tab_add:
        st.markdown("#### Enter Student Academic Information")
        st.caption(f"Note: All subject marks are out of 100. Minimum passing mark is **{PASS_MARKS}/100** in every subject.")

        with st.form("form_add_student", clear_on_submit=False):
            col_r, col_n = st.columns([1, 2])
            with col_r:
                roll_no = st.text_input("Roll Number *", placeholder="e.g. MCA101").strip()
            with col_n:
                name = st.text_input("Student Full Name *", placeholder="e.g. Rahul Sharma").strip()

            col_c, col_s = st.columns(2)
            with col_c:
                class_name = st.text_input("Class / Degree *", value="MCA I Semester").strip()
            with col_s:
                semester = st.selectbox(
                    "Semester *",
                    ["Semester 1", "Semester 2", "Semester 3", "Semester 4"],
                    index=0
                )

            st.markdown("---")
            st.markdown("##### Subject Marks Entry (0 - 100)")

            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                python_marks = st.number_input(
                    "Python Programming",
                    min_value=0.0,
                    max_value=100.0,
                    value=75.0,
                    step=1.0,
                    key="add_python"
                )
                dbms_marks = st.number_input(
                    "Database Management (DBMS)",
                    min_value=0.0,
                    max_value=100.0,
                    value=70.0,
                    step=1.0,
                    key="add_dbms"
                )
            with col_m2:
                networks_marks = st.number_input(
                    "Computer Networks",
                    min_value=0.0,
                    max_value=100.0,
                    value=68.0,
                    step=1.0,
                    key="add_networks"
                )
                web_tech_marks = st.number_input(
                    "Web Technology",
                    min_value=0.0,
                    max_value=100.0,
                    value=80.0,
                    step=1.0,
                    key="add_web_tech"
                )
            with col_m3:
                soft_eng_marks = st.number_input(
                    "Software Engineering",
                    min_value=0.0,
                    max_value=100.0,
                    value=72.0,
                    step=1.0,
                    key="add_soft_eng"
                )

            # Live calculation preview
            preview = calculate_student_metrics(
                python_marks, dbms_marks, networks_marks, web_tech_marks, soft_eng_marks
            )

            st.markdown("---")
            st.markdown("##### Live Result Preview")
            p_col1, p_col2, p_col3, p_col4 = st.columns(4)
            p_col1.metric("Total Marks", f"{preview['total']:.0f} / 500")
            p_col2.metric("Percentage", f"{preview['percentage']:.2f}%")
            p_col3.metric("Grade", preview['grade'])
            p_col4.metric("Status", preview['result'])

            if preview['result'] == "Fail":
                failed_subjects = [sub for sub, stt in preview['subject_status'].items() if stt == "Fail"]
                st.warning(f"⚠️ Passing criteria unmet in: **{', '.join(failed_subjects)}** (< 35 marks)")

            submitted = st.form_submit_button("💾 Save Student Record", type="primary", use_container_width=True)

            if submitted:
                if not roll_no:
                    st.error("❌ Roll Number is mandatory.")
                elif not name:
                    st.error("❌ Student Name is mandatory.")
                elif not class_name:
                    st.error("❌ Class name is mandatory.")
                elif roll_number_exists(roll_no):
                    st.error(f"❌ Roll Number '{roll_no.upper()}' is already registered in the system. Use a unique Roll Number.")
                else:
                    success, msg = add_student(
                        roll_no=roll_no,
                        name=name,
                        class_name=class_name,
                        semester=semester,
                        python=python_marks,
                        dbms=dbms_marks,
                        networks=networks_marks,
                        web_tech=web_tech_marks,
                        soft_eng=soft_eng_marks
                    )
                    if success:
                        st.success(f"✅ {msg}")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")

    # ---------------- TAB 2: EDIT / UPDATE STUDENT ----------------
    with tab_edit:
        st.markdown("#### Search and Modify Existing Student Record")
        df_students = fetch_students()

        if df_students.empty:
            st.info("ℹ️ No students in the database to edit. Please add a student first.")
        else:
            roll_options = df_students["roll_no"].tolist()
            student_labels = {
                row["roll_no"]: f"{row['roll_no']} - {row['name']} ({row['class_name']})"
                for _, row in df_students.iterrows()
            }

            selected_roll = st.selectbox(
                "Select Student to Edit",
                options=roll_options,
                format_func=lambda x: student_labels.get(x, x),
                key="edit_student_selector"
            )

            current_student = get_student_by_roll(selected_roll)
            if current_student:
                with st.form("form_edit_student"):
                    st.markdown(f"**Modifying Record for:** `{current_student['roll_no']}`")

                    col_en, col_ec = st.columns(2)
                    with col_en:
                        edit_name = st.text_input("Student Name *", value=current_student["name"])
                    with col_ec:
                        edit_class = st.text_input("Class *", value=current_student["class_name"])

                    sem_val = current_student.get("semester", "Semester 1")
                    sem_opts = ["Semester 1", "Semester 2", "Semester 3", "Semester 4"]
                    sem_idx = sem_opts.index(sem_val) if sem_val in sem_opts else 0
                    edit_sem = st.selectbox("Semester", sem_opts, index=sem_idx)

                    st.markdown("---")
                    st.markdown("##### Update Subject Marks (0 - 100)")
                    em_c1, em_c2, em_c3 = st.columns(3)
                    with em_c1:
                        edit_python = st.number_input(
                            "Python",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(current_student["python"]),
                            step=1.0
                        )
                        edit_dbms = st.number_input(
                            "Database Management (DBMS)",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(current_student["dbms"]),
                            step=1.0
                        )
                    with em_c2:
                        edit_networks = st.number_input(
                            "Computer Networks",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(current_student["networks"]),
                            step=1.0
                        )
                        edit_web = st.number_input(
                            "Web Technology",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(current_student["web_technology"]),
                            step=1.0
                        )
                    with em_c3:
                        edit_soft = st.number_input(
                            "Software Engineering",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(current_student["software_engineering"]),
                            step=1.0
                        )

                    preview_edit = calculate_student_metrics(
                        edit_python, edit_dbms, edit_networks, edit_web, edit_soft
                    )

                    st.markdown("---")
                    ep1, ep2, ep3, ep4 = st.columns(4)
                    ep1.metric("Updated Total", f"{preview_edit['total']:.0f} / 500")
                    ep2.metric("Updated Percentage", f"{preview_edit['percentage']:.2f}%")
                    ep3.metric("Updated Grade", preview_edit['grade'])
                    ep4.metric("Updated Result", preview_edit['result'])

                    update_btn = st.form_submit_button("🔄 Update Record", type="primary", use_container_width=True)

                    if update_btn:
                        if not edit_name.strip() or not edit_class.strip():
                            st.error("❌ Student Name and Class cannot be empty.")
                        else:
                            success, msg = update_student(
                                roll_no=selected_roll,
                                name=edit_name,
                                class_name=edit_class,
                                semester=edit_sem,
                                python=edit_python,
                                dbms=edit_dbms,
                                networks=edit_networks,
                                web_tech=edit_web,
                                soft_eng=edit_soft
                            )
                            if success:
                                st.success(f"✅ {msg}")
                                st.rerun()
                            else:
                                st.error(f"❌ {msg}")

    # ---------------- TAB 3: DELETE STUDENT ----------------
    with tab_delete:
        st.markdown("#### Delete Student Record")
        df_students = fetch_students()

        if df_students.empty:
            st.info("ℹ️ No records to delete.")
        else:
            del_options = df_students["roll_no"].tolist()
            del_labels = {
                row["roll_no"]: f"{row['roll_no']} - {row['name']} ({row['class_name']})"
                for _, row in df_students.iterrows()
            }

            del_roll = st.selectbox(
                "Select Roll Number to Delete",
                options=del_options,
                format_func=lambda x: del_labels.get(x, x),
                key="delete_student_selector"
            )

            student_to_del = get_student_by_roll(del_roll)
            if student_to_del:
                st.warning(
                    f"⚠️ You are about to permanently remove **{student_to_del['name']}** "
                    f"(Roll No: `{student_to_del['roll_no']}`, Class: `{student_to_del['class_name']}`)."
                )

                confirm_del = st.checkbox(
                    f"I understand this permanently removes student {del_roll} from the database.",
                    key="confirm_delete_checkbox"
                )

                if st.button("🗑️ Permanently Delete Record", type="secondary", disabled=not confirm_del):
                    success, msg = delete_student(del_roll)
                    if success:
                        st.success(f"✅ {msg}")
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")

