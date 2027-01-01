# AI Resume Screening System

Ranks PDF, DOCX and TXT resumes against a job description.
Streamlit (dashboard) sends files to Flask (API), which parses and scores them.

## Requirements
Windows, VS Code, and 64-bit Python 3.11 or 3.12 (tick "Add Python to PATH" when installing).
Internet is needed for installation and the first screening (model download).

## Run in VS Code with Windows CMD
1. Extract the ZIP. In VS Code: File > Open Folder > `AI_Resume_Screening_System`.
2. Terminal > New Terminal, then choose **Command Prompt** from the arrow beside `+`.
3. Run these one at a time:

        python -m venv venv
        venv\Scripts\activate
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        python app.py

4. Open http://localhost:8501. Press Ctrl+C in the terminal to stop.

Next time, run only `venv\Scripts\activate` and `python app.py`.

To run the services separately, use two terminals (activate venv in both):
`python -m backend.flask_app` and `streamlit run frontend/streamlit_app.py`.

## Try it
Upload `data/job_descriptions/python_ml_developer.txt` as the job file and the three files
in `data/resumes`. Priya Sharma should rank first.

## How the score works
50% required skills found, 30% semantic similarity (all-MiniLM-L6-v2),
20% TF-IDF cosine similarity. If a part is unavailable, the others are reweighted.
Change `WEIGHTS` in `backend/matching_engine.py`. Add skills in `backend/skill_extractor.py`.

## API
`GET /api/health`, `POST /api/screen` (form fields: `job_description` or `job_file`, and `resumes`).

## Folders
`backend/` parsing, extraction, matching, API. `models/` semantic model. `frontend/` dashboard.
`utils/` validation. `data/` samples. `outputs/reports/` a place to keep downloaded reports.

## Problems
- `python` not found: try `py -3.12 -m venv venv`.
- Port 5000 or 8501 busy: close the other program using it.
- PyTorch DLL error: install the Microsoft Visual C++ Redistributable (x64).
- Scanned PDFs have no text and need OCR first.

## Limits
Extraction is rule based, so check names and sections against the original resume.
Scores are a screening aid; a person should make the hiring decision.
