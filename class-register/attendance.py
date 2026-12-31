import datetime

import pandas as pd
import streamlit as st

import db

DAY_QUERY = """
SELECT s.id, s.roll_no, s.name, at.present
FROM students s
LEFT JOIN attendance at ON at.student_id = s.id AND at.day = ?
WHERE s.class_id = ?
ORDER BY s.roll_no
"""

SAVE_QUERY = """
INSERT INTO attendance (student_id, day, present) VALUES (?, ?, ?)
ON CONFLICT (student_id, day) DO UPDATE SET present = excluded.present
"""

SUMMARY_QUERY = """
SELECT s.roll_no, s.name, SUM(at.present) AS attended, COUNT(*) AS days,
        ROUND(100.0 * SUM(at.present) / COUNT(*), 1) AS pct
FROM attendance at
JOIN students s ON s.id = at.student_id
WHERE s.class_id = ?
GROUP BY s.id
ORDER BY s.roll_no
"""


def show(class_id):
    st.header("Attendance")
    today = datetime.date.today()
    day = st.date_input("Date", today, max_value=today).isoformat()

    rows = db.run(DAY_QUERY, (day, class_id))
    if not rows:
        st.info("Add students to this class first.")
        return
    if any(r["present"] is not None for r in rows):
        st.caption("Attendance has been saved for this date. You can correct it below.")
    else:
        st.caption("Not saved yet. Untick anyone who is absent, then save.")

    table = pd.DataFrame(rows).set_index("id")
    # Students with no record for this date start as present
    table["present"] = table["present"].map(lambda value: value !=0).astype(bool)

    with st.form(f"attendance_{class_id}_{day}"):
        edited = st.data_editor(
            table,
            hide_index=True,
            disabled=["roll_no", "name"],
            column_config={
                "roll_no": "Roll no.",
                "name": "Name",
                "present": st.column_config.CheckboxColumn("Present"),
            },
            key=f"attendance_editor_{class_id}_{day}")
        if st.form_submit_button("Save attendance"):
            for student_id, present in edited["present"].items():
                db.run(SAVE_QUERY, (int(student_id), day, int(present)))
            st.success("Attendance saved.")

    summary = db.run(SUMMARY_QUERY, (class_id,))
    if summary:
        st.subheader("Attendance so far")
        st.dataframe(summary, hide_index=True,
                     column_config={"roll_no": "Roll no.", "name": "Name",
                                    "attendance": "Days present",
                                    "days": "Days recorded", "pct": "Attendance %"})