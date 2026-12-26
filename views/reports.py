"""Reports with CSV export."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from services import report_service as rep
from utils import ui
from utils.helpers import class_label


def _table(rows, title_map: dict, filename: str, key: str) -> None:
    if not rows:
        ui.empty_state("No data yet for this report.", "📊")
        return
    df = pd.DataFrame(rows)
    df = df[[c for c in title_map if c in df.columns]].rename(columns=title_map)
    st.dataframe(df, hide_index=True, width="stretch")
    csv_rows = [{title_map[k]: r.get(k) for k in title_map if k in r} for r in rows]   # same column order as on screen
    st.download_button("⬇️ Download CSV", rep.to_csv(csv_rows), file_name=filename, mime="text/csv", key=f"csv_{key}")


def render(actor: dict) -> None:
    ui.hero("Reports", "Live numbers from the school database. Every report can be downloaded as CSV.", "📊")
    cols = {"student": "Student", "class_name": "Class", "section": "Section", "roll": "Roll", "event": "Event",
            "topic": "Topic", "status": "Status", "marks": "Marks", "updated_at": "Last updated (UTC)"}
    reports = {
        "Event participation": lambda: _event_report(actor),
        "Class participation": lambda: _class_report(actor),
        "Submission status": lambda: _status_report(actor),
        "Waiting for review": lambda: _table(rep.pending_reviews(actor), cols, "pending_reviews.csv", "pend"),
        "Approved work": lambda: _table(rep.approved_projects(actor), cols, "approved_projects.csv", "appr"),
        "Rejected work": lambda: _table(rep.rejected_projects(actor), cols, "rejected_projects.csv", "rej"),
        "Certificates": lambda: _table(rep.certificate_stats(actor), {
            "event": "Event", "issued": "Issued", "revoked": "Revoked", "achievement": "Achievement",
            "participation": "Participation"}, "certificates.csv", "cert"),
        "Deadlines": lambda: _table(rep.deadline_completion(actor), {
            "event": "Event", "class_name": "Class", "section_name": "Section", "topic": "Topic", "deadline": "Deadline",
            "students": "Students", "submitted": "Submitted", "missing": "Not submitted",
            "deadline_passed": "Deadline passed", "completion_pct": "Completion %"}, "deadline_completion.csv", "dl"),
    }
    choice = st.selectbox("Choose a report", list(reports), key="report_choice")
    reports[choice]()


def _event_report(actor):
    rows = rep.event_participation(actor)
    _table(rows, {"event": "Event", "status": "Event status", "assigned_students": "Assigned students",
                  "submitted": "Submitted", "approved": "Approved", "rejected": "Rejected / corrections",
                  "pending": "Pending", "participation_pct": "Participation %"}, "event_participation.csv", "ev")
    if rows:
        st.bar_chart(pd.DataFrame(rows).set_index("event")[["assigned_students", "submitted", "approved"]])


def _class_report(actor):
    rows = rep.class_participation(actor)
    for r in rows:
        r["class_label"] = class_label(r["class_name"])
    _table(rows, {"class_label": "Class", "section_name": "Section", "students": "Students",
                  "participated": "Participated", "approved": "Approved", "participation_pct": "Participation %"},
           "class_participation.csv", "cls")


def _status_report(actor):
    rows = rep.status_summary(actor)
    _table(rows, {"status": "Status", "count": "Submissions"}, "submission_status.csv", "stat")
    if rows:
        st.bar_chart(pd.DataFrame(rows).set_index("status"))
