"""Recruiter dashboard."""
import io
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.helpers import safe_cell  # noqa: E402

API = "http://127.0.0.1:5000/api/screen"

st.set_page_config(page_title="Resume Screening", page_icon="📄", layout="wide")
st.set_page_config(page_title="Resume Screening", page_icon="📄", layout="wide")

import threading
import time
from backend.flask_app import app as flask_app

@st.cache_resource
def start_api():
    try:
        requests.get("http://127.0.0.1:5000/api/health", timeout=1)
    except requests.RequestException:
        threading.Thread(target=flask_app.run, daemon=True,
                         kwargs={"host": "127.0.0.1", "port": 5000}).start()
        time.sleep(1)

start_api()

st.title("AI Resume Screening")
st.write("Add a job description and resumes to get a ranked shortlist.")
st.title("AI Resume Screening")
st.write("Add a job description and resumes to get a ranked shortlist.")

with st.sidebar:
    st.header("Job and resumes")
    job_file = st.file_uploader("Job description file", type=["pdf", "docx", "txt"])
    job_text = st.text_area("Or paste the job description", height=200,
                            disabled=job_file is not None)
    resumes = st.file_uploader("Resumes", type=["pdf", "docx", "txt"], accept_multiple_files=True)
    run = st.button("Screen resumes", type="primary")

if run:
    st.session_state.pop("result", None)
    if not resumes or not (job_file or job_text.strip()):
        st.error("Add a job description and at least one resume.")
    else:
        files = [("resumes", (f.name, f.getvalue())) for f in resumes]
        if job_file:
            files.append(("job_file", (job_file.name, job_file.getvalue())))
        try:
            with st.spinner("Screening. The first run downloads the AI model..."):
                response = requests.post(API, data={"job_description": job_text},
                                         files=files, timeout=600)
            body = response.json()
            if response.ok:
                st.session_state.result = body
            else:
                st.error(body.get("error", "Screening failed."))
        except requests.ConnectionError:
            st.error("The Flask backend is not running. Start the project with: python app.py")
        except (requests.RequestException, ValueError) as error:
            st.error(f"Could not get results: {error}")

result = st.session_state.get("result")
if not result:
    st.info("Results appear here. To try it, use the files in the data folder.")
    st.stop()

candidates, job = result["candidates"], result["job"]
for item in result["failed"]:
    st.warning(f"{item['file']}: {item['reason']}")
if not result["semantic_used"]:
    st.warning("The semantic model could not load, so scores use skills and TF-IDF only. "
               "Connect to the internet and run again.")
if not job["skills"]:
    st.warning("No known skills found in the job description, so skills are not scored.")

cols = st.columns(4)
cols[0].metric("Resumes uploaded", result["uploaded"])
cols[1].metric("Candidates screened", len(candidates))
cols[2].metric("Average score", f"{sum(c['score'] for c in candidates) / len(candidates):.1f}%")
cols[3].metric("Top candidate", f"{candidates[0]['score']}%")
st.caption(f"Highest match: {candidates[0]['name']} ({candidates[0]['file']})")

table = pd.DataFrame([{
    "Rank": c["rank"], "Name": c["name"], "Email": c["email"], "Phone": c["phone"],
    "Match %": c["score"], "Skills %": c["skill_score"], "Semantic %": c["semantic_score"],
    "TF-IDF %": c["tfidf_score"], "Matched skills": ", ".join(c["matched_skills"]),
    "Missing skills": ", ".join(c["missing_skills"]), "File": c["file"],
} for c in candidates])

ranking, charts, details, export = st.tabs(["Ranking", "Charts", "Candidate details", "Export"])

with ranking:
    st.dataframe(table, hide_index=True)
    with st.expander("What the job description asks for"):
        st.write("**Skills:**", ", ".join(job["skills"]) or "None detected")
        st.write("**Education:**", ", ".join(job["education"]) or "Not stated")
        st.write("**Minimum experience (years):**", job["min_years"] or "Not stated")
        st.write("**Keywords:**", ", ".join(job["keywords"]))

with charts:
    labels = table["Rank"].astype(str) + ". " + table["Name"]
    fig = px.bar(table.assign(Candidate=labels), x="Match %", y="Candidate", orientation="h",
                 range_x=[0, 100], title="Match score by candidate",
                 color_discrete_sequence=["#1F5C73"])
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig)
    if job["skills"]:
        counts = pd.DataFrame({
            "Skill": job["skills"],
            "Candidates": [sum(s in c["matched_skills"] for c in candidates) for s in job["skills"]],
        })
        st.plotly_chart(px.bar(counts, x="Skill", y="Candidates", title="Who has each required skill",
                               color_discrete_sequence=["#C58B2B"]))

with details:
    index = st.selectbox("Candidate", range(len(candidates)),
                         format_func=lambda i: f"{i + 1}. {candidates[i]['name']} ({candidates[i]['file']})")
    c = candidates[index]
    st.subheader(c["name"])
    st.text(f"Email: {c['email']}\nPhone: {c['phone']}")
    st.progress(min(c["score"] / 100, 1.0), text=f"{c['score']}% match")
    left, right = st.columns(2)
    left.success("Matched skills: " + (", ".join(c["matched_skills"]) or "none"))
    right.error("Missing skills: " + (", ".join(c["missing_skills"]) or "none"))
    st.write("**All extracted skills:**", ", ".join(c["skills"]) or "None detected")
    for key in ("education", "experience", "certifications", "projects"):
        st.markdown(f"**{key.title()}**")
        st.text(c[key] or "Not found")

with export:
    cutoff = st.slider("Shortlist candidates scoring at least (%)", 0, 100, 50)
    shortlist = table[table["Match %"] >= cutoff]
    st.write(f"{len(shortlist)} of {len(table)} candidates shortlisted.")
    st.dataframe(shortlist, hide_index=True)

    safe_all = table.apply(lambda col: col.map(safe_cell))
    safe_short = shortlist.apply(lambda col: col.map(safe_cell))
    summary = pd.DataFrame({
        "Item": ["Generated", "Uploaded", "Screened", "Shortlisted", "Cutoff %", "Required skills"],
        "Value": [datetime.now().strftime("%Y-%m-%d %H:%M"), result["uploaded"], len(table),
                  len(shortlist), cutoff, ", ".join(job["skills"])],
    })
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Summary", index=False)
        safe_short.to_excel(writer, sheet_name="Shortlist", index=False)
        safe_all.to_excel(writer, sheet_name="All candidates", index=False)
    a, b = st.columns(2)
    a.download_button("Download shortlist (CSV)", safe_short.to_csv(index=False).encode("utf-8-sig"),
                      "shortlist.csv", "text/csv", disabled=shortlist.empty)
    b.download_button("Download screening report (Excel)", buffer.getvalue(), "screening_report.xlsx")
