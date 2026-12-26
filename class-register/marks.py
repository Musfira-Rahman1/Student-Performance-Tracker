import datetime

import pandas as pd
import streamlit as st

import db


def show(class_id):
    st.header("Marks")

    with st.expander("Create a test"):
        with st.form("new_test", clear_on_submit=True):
            subject = st.text_input("Subject", placeholder="Maths")
            title = st.text_input("Test title", placeholder="Unit test 1")
            held_on = st.date_input("Date", datetime.date.today())
            max_marks = st.number_input("Maximum marks", min_value=1.0, value=100.0)
            if st.form_submit_button("Create test"):
                if subject.strip() and title.strip():
                    db.run(
                        "INSERT INTO assessments(class_id, subject, title, held_on, max_marks) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (class_id, subject.strip(), title.strip(), held_on.isoformat(), max_marks))
                    st.success("Test created.")
                else:
                    st.error("Enter both a subject and a title.")

    tests = db.run(
        "SELECT * FROM assessments WHERE class_id = ? ORDER BY held_on DESC, id DESC",
        (class_id,))
    if not tests:
        st.info("Create a test to start entering marks.")
        return

    by_id = {t["id"]: t for t in tests}
    test_id = st.selectbox(
        "Test", list(by_id),
        format_func=lambda i: f"{by_id[i]['subject']}: {by_id[i]['title']} ({by_id[i]['held_on']})")
    max_marks = by_id[test_id]["max_marks"]

    rows = db.run(
        "SELECT s.id, s.roll_no, s.name, sc.marks FROM students s "
        "LEFT JOIN scores sc ON sc.student_id = s.id AND sc.assessment_id = ? "
        "WHERE s.class_id = ? ORDER BY s.roll_no",
        (test_id, class_id))
    if not rows:
        st.info("Add students to this class first.")
        return

    table = pd.DataFrame(rows).set_index("id")
    table["marks"] = table["marks"].astype(float)

    with st.form(f"scores_{test_id}"):
        st.caption(f"Out of {max_marks:g}. Leave a cell blank if the student was absent.")
        edited = st.data_editor(
            table,
            hide_index=True,
            disabled=["roll_no", "name"],
            column_config={
                "roll_no": "Roll no.",
                "name": "Name",
                "marks": st.column_config.NumberColumn(
                    "Marks", min_value=0.0, max_value=max_marks),
            },
            key=f"editor_{test_id}")
        if st.form_submit_button("Save marks"):
            for student_id, value in edited["marks"].items():
                db.run(
                    "INSERT INTO scores (assessment_id, student_id, marks) VALUES (?,?,?) "
                    "ON CONFLICT(assessment_id, student_id) DO UPDATE SET marks=excluded.marks",
                    (test_id, int(student_id), None if pd.isna(value) else float(value)))
            st.success("Marks saved.")