"""REST API. Run alone with: python -m backend.flask_app"""
from flask import Flask, jsonify, request

from backend.matching_engine import screen
from backend.resume_parser import extract_text

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.post("/api/screen")
def screen_resumes():
    job_text = request.form.get("job_description", "").strip()
    job_file = request.files.get("job_file")
    try:
        if job_file:
            job_text = extract_text(job_file.filename, job_file.read())
    except ValueError as error:
        return jsonify(error=f"Job description: {error}"), 400
    if len(job_text) < 30:
        return jsonify(error="Enter a job description of at least 30 characters."), 400

    files = request.files.getlist("resumes")
    if not files:
        return jsonify(error="Upload at least one resume."), 400

    resumes, failed = [], []
    for file in files:
        try:
            resumes.append((file.filename, extract_text(file.filename, file.read())))
        except ValueError as error:
            failed.append({"file": file.filename, "reason": str(error)})
    if not resumes:
        reasons = "; ".join(f"{f['file']}: {f['reason']}" for f in failed)
        return jsonify(error=f"No resume could be read. {reasons}"), 400

    try:
        result = screen(job_text, resumes)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except Exception:
        app.logger.exception("Screening failed")
        return jsonify(error="Screening failed. See the terminal for details."), 500
    result.update(uploaded=len(files), failed=failed)
    return jsonify(result)


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="The upload is larger than 50 MB in total."), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
