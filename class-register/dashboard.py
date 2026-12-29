import pandas as pd
import streamlit as st

import db

LOW_AVERAGE = 40 # flag an average below this percentage
BIG_DROP = 15 # flag a fall of this many percentage points

QUERY = """
SELECT s.id, s.roll_no, s.name, a.subject, a.title, a.held_on,
       a.id AS test_id, 100.0 * sc.marks / a.max_marks AS pct
FROM scores sc
JOIN students s ON s.id = sc.student_id
JOIN assessments a ON a.id = sc.assessment_id
WHERE s.class_id = ? AND sc.marks IS NOT NULL
ORDER BY a.held_on, a.id
"""


def summarise(df):
    """ One row per student: average, weakest subject and any warnings."""
    result = []
    for (_, roll_no, name), own in df.groupby(["id", "roll_no", "name"]):
        average = own["pct"].mean()
        by_subject = own.groupby("subject")["pct"].mean()
        reasons = []
        if average < LOW_AVERAGE:
            reasons.append("low average")
        for subject, tests in own.groupby("subject"):
            if len(tests) > 1:
                change = tests["pct"].iloc[-1] - tests["pct"].iloc[-2]
                if change <= -BIG_DROP:
                    reasons.append(f"{subject} down {-change:.0f} points")
        result.append({
            "Roll no.": roll_no,
            "Name": name,
            "Average %": round(average, 1),
            "Weakest subject": by_subject.idxmin() if len(by_subject) > 1 else "-",
            "Needs attention": ", ".join(reasons),
        })
    return pd.DataFrame(result)


def show(class_id):
    st.header("Performance")
    rows = db.run(QUERY, (class_id,))
    if not rows:
        st.info("Save some marks to see the dashboard.")
        return

    df = pd.DataFrame(rows)
    summary = summarise(df)
    st.dataframe(summary, hide_index=True,)

    flagged = summary[summary["Needs attention"] != ""]
    if not flagged.empty:
        st.warning(f"{len(flagged)} student(s) need attention.")

    names = {r["id"]: f"{r['roll_no']}. {r['name']}" for r in rows}
    chosen = st.selectbox("Student trend", sorted(names, key=names.get),
                          format_func=names.get)
    own = df[df["id"] == chosen]
    trend = own.pivot_table(index="held_on", columns="subject", values="pct")
    st.line_chart(trend)
    st.dataframe(own[["held_on", "subject", "title", "pct"]], hide_index=True)