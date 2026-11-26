"""Part 3: Flask web app. Run:  python app.py   then open http://localhost:5000"""
import os
import tempfile
import uuid
from pathlib import Path

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from pipeline import ingest, process_resume
from storage import init_db, load_resume
from ner import parse_resume
from recommend import recommend, resume_from_parsed
from matcher import evaluate

BASE = Path(__file__).parent
DB_PATH = str(BASE / "screener.db")
ALLOWED = {".pdf", ".docx", ".txt"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024        # reject uploads over 5 MB


def _save_upload(file_storage, folder):
    """Save an uploaded file under a random name (keeps the extension) and return its path, or None if not allowed."""
    ext = Path(secure_filename(file_storage.filename or "")).suffix.lower()
    if ext not in ALLOWED:
        return None
    path = os.path.join(folder, uuid.uuid4().hex + ext)
    file_storage.save(path)
    return path


@app.route("/")
def index():
    """Upload form."""
    return render_template("index.html", error=None)


@app.route("/evaluate", methods=["POST"])
def evaluate_route():
    """Receive resume + JD, run the pipeline (Parts 1-2), show results."""
    resume_file = request.files.get("resume")
    jd_file = request.files.get("jd_file")
    jd_text = (request.form.get("jd_text") or "").strip()
    title = (request.form.get("title") or "Job").strip()[:100]

    if not resume_file or not resume_file.filename:
        return render_template("index.html", error="Please upload a resume (PDF, DOCX or TXT)."), 400
    if not jd_text and not (jd_file and jd_file.filename):
        return render_template("index.html", error="Please paste a job description or upload one."), 400

    with tempfile.TemporaryDirectory() as tmp:               # uploads are deleted right after processing
        resume_path = _save_upload(resume_file, tmp)
        if jd_text:
            jd_path = os.path.join(tmp, "jd.txt")
            Path(jd_path).write_text(jd_text, encoding="utf-8")
        else:
            jd_path = _save_upload(jd_file, tmp)
        if not resume_path or not jd_path:
            return render_template("index.html", error="Unsupported file type. Use PDF, DOCX or TXT."), 400
        try:
            rid, jid, r, j = ingest(resume_path, jd_path, title, DB_PATH)
        except Exception as e:                                # corrupt PDF, unreadable DOCX, etc.
            return render_template("index.html", error=f"Could not read the file: {e}"), 400

    conn = init_db(DB_PATH)
    result = evaluate(conn, rid, jid)
    recs = recommend(load_resume(conn, rid))
    conn.close()
    return render_template("result.html", res=result, name=r["name"] or "Candidate", title=title,
                           removed=r["removed"], jd=j["parsed"], parsed=r["parsed"], recs=recs)


@app.route("/recommend", methods=["POST"])
def recommend_route():
    """Resume-only career suggestions: best-fit roles and sample openings. Nothing is stored in the database."""
    resume_file = request.files.get("resume")
    if not resume_file or not resume_file.filename:
        return render_template("index.html", error="Please upload a resume (PDF, DOCX or TXT)."), 400
    with tempfile.TemporaryDirectory() as tmp:
        path = _save_upload(resume_file, tmp)
        if not path:
            return render_template("index.html", error="Unsupported file type. Use PDF, DOCX or TXT."), 400
        try:
            r = process_resume(path)
        except Exception as e:
            return render_template("index.html", error=f"Could not read the file: {e}"), 400
    recs = recommend(resume_from_parsed(r["parsed"]))
    return render_template("recommend.html", name=r["name"] or "Candidate", parsed=r["parsed"], removed=r["removed"], recs=recs)


if __name__ == "__main__":
    app.run(debug=False)   # keep debug off: the debugger lets anyone who can reach the page run code
