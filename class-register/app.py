import sqlite3
import streamlit as st
import db
import marks
import dashboard

st.set_page_config(page_title="Class register")
db.init()
st.title("Class register")

with st.sidebar:
    with st.form("new_class", clear_on_submit=True):
        name = st.text_input("New class name", placeholder="Grade 8 A")
        if st.form_submit_button("Add class") and name.strip():
            try:
                db.run("INSERT INTO classes (name) VALUES (?)", (name.strip(),))
            except sqlite3.IntegrityError:
                st.error("That class already exists.")
    classes = {c["name"]: c["id"] for c in db.run("SELECT * FROM classes")}
    chosen = st.selectbox("Class", list(classes)) if classes else None

if not chosen:
    st.info("Add your first class in the sidebar.")
    st.stop()

class_id = classes[chosen]

next_roll = db.run("SELECT COALESCE(MAX(roll_no), 0) + 1 AS n FROM students WHERE class_id = ?",
                   (class_id,))[0]["n"]

# Show the success message saved before the rerun
if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

with st.form("new_student", clear_on_submit=True):
    roll = st.number_input("Roll number", min_value=1, step=1,
                           value=next_roll,
                           key=f"roll_{class_id}_{next_roll}")
    student = st.text_input("Student name", placeholder="John Doe")
    if st.form_submit_button("Add student"):
        if not student.strip():
            st.error("Enter the student's name.")
        else:
            try:
                db.run("INSERT INTO students (class_id, roll_no, name) VALUES (?, ?, ?)",
                       (class_id, int(roll), student.strip()))
                st.session_state["message"] = f"Added {student.strip()}."
                st.rerun()
            except sqlite3.IntegrityError:
                st.error("That roll number is already used in this class.")

rows = db.run("SELECT roll_no, name FROM students WHERE class_id = ? ORDER BY roll_no",
              (class_id,))
st.subheader(f"{chosen}: {len(rows)} students")
if rows:
    st.dataframe(rows, hide_index=True,
                 column_config={"roll_no": "Roll no.", "name": "Name"})
marks.show(class_id)
dashboard.show(class_id)