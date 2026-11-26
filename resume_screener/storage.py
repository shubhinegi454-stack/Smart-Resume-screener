"""Stage 6: SQLite storage. Note there is deliberately NO college/institution column,
and the original (un-anonymized) text is never stored. The candidate's name lives only in
`candidates.display_name` for the UI; scoring tables never see it."""
import json
import sqlite3
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates(id INTEGER PRIMARY KEY AUTOINCREMENT, display_name TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS resumes(id INTEGER PRIMARY KEY AUTOINCREMENT, candidate_id INTEGER REFERENCES candidates(id),
    anonymized_text TEXT, total_exp_years REAL);
CREATE TABLE IF NOT EXISTS resume_skills(resume_id INTEGER REFERENCES resumes(id), skill TEXT,
    in_skills_section INTEGER, in_experience INTEGER);
CREATE TABLE IF NOT EXISTS education(resume_id INTEGER REFERENCES resumes(id), degree TEXT, level TEXT,
    field TEXT, grad_year INTEGER, ongoing INTEGER);
CREATE TABLE IF NOT EXISTS experience(resume_id INTEGER REFERENCES resumes(id), label TEXT, start TEXT, end TEXT, months INTEGER);
CREATE TABLE IF NOT EXISTS certifications(resume_id INTEGER REFERENCES resumes(id), name TEXT);
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, jd_text TEXT, min_years REAL);
CREATE TABLE IF NOT EXISTS job_skills(job_id INTEGER REFERENCES jobs(id), skill TEXT, importance TEXT);
CREATE TABLE IF NOT EXISTS job_requirements(job_id INTEGER REFERENCES jobs(id), kind TEXT, value TEXT);
CREATE TABLE IF NOT EXISTS scores(id INTEGER PRIMARY KEY AUTOINCREMENT, resume_id INTEGER, job_id INTEGER,
    skill_score REAL, requirement_score REAL, semantic_score REAL, final_score REAL, stars REAL,
    details_json TEXT, created_at TEXT);
"""


def init_db(path="screener.db"):
    """Open (and create if needed) the database."""
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def save_resume(conn, display_name, anonymized_text, parsed):
    """Insert one parsed resume across its tables; returns resume id."""
    cur = conn.cursor()
    cur.execute("INSERT INTO candidates(display_name, created_at) VALUES (?,?)",
                (display_name, datetime.now().isoformat()))
    cur.execute("INSERT INTO resumes(candidate_id, anonymized_text, total_exp_years) VALUES (?,?,?)",
                (cur.lastrowid, anonymized_text, parsed["experience"]["total_years"]))
    rid = cur.lastrowid
    cur.executemany("INSERT INTO resume_skills VALUES (?,?,?,?)",
                    [(rid, s, int(s in parsed["skills_listed"]), int(s in parsed["skills_in_experience"]))
                     for s in parsed["skills"]])
    cur.executemany("INSERT INTO education VALUES (?,?,?,?,?,?)",
                    [(rid, e["degree"], e["level"], e["field"], e["grad_year"], int(e["ongoing"]))
                     for e in parsed["education"]])
    cur.executemany("INSERT INTO experience VALUES (?,?,?,?,?)",
                    [(rid, p["label"], p["start"], p["end"], p["months"]) for p in parsed["experience"]["periods"]])
    cur.executemany("INSERT INTO certifications VALUES (?,?)", [(rid, c) for c in parsed["certifications"]])
    conn.commit()
    return rid


def save_job(conn, title, jd_text, parsed):
    """Insert one parsed job description; returns job id."""
    cur = conn.cursor()
    cur.execute("INSERT INTO jobs(title, jd_text, min_years) VALUES (?,?,?)", (title, jd_text, parsed["min_years"]))
    jid = cur.lastrowid
    cur.executemany("INSERT INTO job_skills VALUES (?,?,?)",
                    [(jid, s, "required") for s in parsed["required_skills"]] +
                    [(jid, s, "preferred") for s in parsed["preferred_skills"]])
    cur.executemany("INSERT INTO job_requirements VALUES (?,?,?)",
                    [(jid, "degree_level", d) for d in parsed["degree_levels"]] +
                    [(jid, "field", f) for f in parsed["fields"]])
    conn.commit()
    return jid


def load_resume(conn, rid):
    """Read a resume back as a parsed-style dict (used by the scoring stage in Part 2)."""
    c = conn.cursor()
    text, yrs = c.execute("SELECT anonymized_text, total_exp_years FROM resumes WHERE id=?", (rid,)).fetchone()
    skills = c.execute("SELECT skill, in_skills_section, in_experience FROM resume_skills WHERE resume_id=?", (rid,)).fetchall()
    return {
        "anonymized_text": text, "total_years": yrs,
        "skills": [s[0] for s in skills],
        "skills_listed": [s[0] for s in skills if s[1]],
        "skills_in_experience": [s[0] for s in skills if s[2]],
        "education": [dict(zip(("degree", "level", "field", "grad_year", "ongoing"), r)) for r in
                      c.execute("SELECT degree, level, field, grad_year, ongoing FROM education WHERE resume_id=?", (rid,))],
        "periods": [dict(zip(("label", "start", "end", "months"), r)) for r in
                    c.execute("SELECT label, start, end, months FROM experience WHERE resume_id=?", (rid,))],
        "certifications": [r[0] for r in c.execute("SELECT name FROM certifications WHERE resume_id=?", (rid,))],
    }


def load_job(conn, jid):
    """Read a job back as a parsed-style dict."""
    c = conn.cursor()
    text, min_years = c.execute("SELECT jd_text, min_years FROM jobs WHERE id=?", (jid,)).fetchone()
    sk = c.execute("SELECT skill, importance FROM job_skills WHERE job_id=?", (jid,)).fetchall()
    rq = c.execute("SELECT kind, value FROM job_requirements WHERE job_id=?", (jid,)).fetchall()
    return {"jd_text": text, "min_years": min_years,
            "required_skills": [s for s, i in sk if i == "required"],
            "preferred_skills": [s for s, i in sk if i == "preferred"],
            "degree_levels": [v for k, v in rq if k == "degree_level"],
            "fields": [v for k, v in rq if k == "field"]}
