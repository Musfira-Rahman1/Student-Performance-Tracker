import pandas as pd
import streamlit as st

import db
from attendance import SUMMARY_QUERY
from dashboard import QUERY, summarise

LOW_ATTENDANCE = 75
MIN_DAYS = 5


def find_flags(class_id):
    """Return one row per student who needs follow-up."""
    flags = {} # roll number -> (name, list of reasons)

    for row in db.run(SUMMARY_QUERY, (class_id,)):
        if row["days"] >= MIN_DAYS and row["pct"] < LOW_ATTENDANCE:
            flags[row["roll_no"]] = (row["name"], [f"attendance {row['pct']:g}%"])

    scores = db.run(QUERY, (class_id,))
    if scores:
        for row in summarise(pd.DataFrame(scores)).to_dict("records"):
            if row["Needs attention"]:
                _, reasons = flags.setdefault(row["Roll no."], (row["Name"], []))
                reasons.append(row["Needs attention"])

    return [{"Roll no.": roll, "Name": name, "Reasons": ", ".join(reasons)}
            for roll, (name, reasons) in sorted(flags.items())]


def show(class_id):
    st.header("Reminders")
    flags = find_flags(class_id)
    if not flags:
        st.success("No students are flagged right now.")
        return
    st.write(f"Students to follow up with: {len(flags)}")
    st.dataframe(flags, hide_index=True)