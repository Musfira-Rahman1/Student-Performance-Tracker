import sqlite3

import streamlit as st

import dashboard
import db
import marks
import students
import attendance
import reminders

st.set_page_config(page_title="Class register")
db.init()


def students_page():
    students.show(class_id, chosen)


def marks_page():
    marks.show(class_id)


def dashboard_page():
    dashboard.show(class_id)

def attendance_page():
    attendance.show(class_id)

def reminders_page():
    reminders.show(class_id)


page = st.navigation([
    st.Page(students_page, title="Students", default=True),
    st.Page(marks_page, title="Marks"),
    st.Page(attendance_page, title="Attendance"),
    st.Page(dashboard_page, title="Dashboard"),
    st.Page(reminders_page, title="Reminders")
])

with st.sidebar:
    with st.form("new_class", clear_on_submit=True):
        name = st.text_input("New class name", placeholder="Grade 8 A")
        if st.form_submit_button("Add class") and name.strip():
            try:
                db.run("INSERT INTO classes (name) VALUES (?)", (name.strip(),))
            except sqlite3.IntegrityError:
                st.error("That class already exists.")
    classes = {c["name"]: c["id"] for c in db.run("SELECT * FROM classes ORDER BY name")}
    chosen = st.selectbox("Class", list(classes)) if classes else None

st.title("Class Register")

if not chosen:
    st.info("Add your first class in the sidebar.")
    st.stop()

class_id = classes[chosen]
page.run()