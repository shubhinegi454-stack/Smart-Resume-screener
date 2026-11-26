"""Glue for Part 1: file -> extract -> clean -> anonymize -> parse -> store."""
from extraction import extract_text
from cleaning import clean_text
from anonymize import extract_name, anonymize
from ner import parse_resume, parse_jd
from storage import init_db, save_resume, save_job


def process_resume(path):
    """Run one resume file through the pipeline. Name is captured BEFORE anonymization."""
    raw = clean_text(extract_text(path))
    name = extract_name(raw)
    anon, removed = anonymize(raw, name)
    return {"name": name, "anonymized_text": anon, "parsed": parse_resume(anon), "removed": removed}


def process_jd(path):
    """Run one job description file through the pipeline."""
    text = clean_text(extract_text(path))
    return {"text": text, "parsed": parse_jd(text)}


def ingest(resume_path, jd_path, jd_title="Job", db_path="screener.db"):
    """Process both files and store them. Returns (resume_id, job_id, resume_result, jd_result)."""
    r, j = process_resume(resume_path), process_jd(jd_path)
    conn = init_db(db_path)
    rid = save_resume(conn, r["name"], r["anonymized_text"], r["parsed"])
    jid = save_job(conn, jd_title, j["text"], j["parsed"])
    conn.close()
    return rid, jid, r, j
