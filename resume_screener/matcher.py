"""Stage 7-8 glue: load a stored resume + job, score, explain, flag, save."""
import json
from datetime import datetime
from storage import load_resume, load_job
from scoring import score_match
from explain import explain
from outliers import find_outliers
from interview import generate_questions


def evaluate(conn, resume_id, job_id, save=True):
    """Full evaluation of one resume against one job. Returns one dict the UI (Part 3) can display."""
    resume, job = load_resume(conn, resume_id), load_job(conn, job_id)
    result = score_match(resume, job)
    result["explanation"] = explain(result, resume, job)
    result["flags"] = find_outliers(resume)
    result["questions"] = generate_questions(result, resume, job)
    if save:
        c = result["components"]
        conn.execute("INSERT INTO scores(resume_id, job_id, skill_score, requirement_score, semantic_score, final_score,"
                     " stars, details_json, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                     (resume_id, job_id, c["skill"], c["requirement"], c["semantic"], result["final"],
                      result["stars"], json.dumps(result), datetime.now().isoformat()))
        conn.commit()
    return result
