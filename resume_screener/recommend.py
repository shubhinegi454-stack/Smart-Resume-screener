"""Career suggestions: best-fit roles for a resume, and sample openings for those roles.
Uses the fast skill + requirement fit (scoring.fit_without_semantic), so it can score every role and posting quickly.
The roles and openings come from data/roles.json and data/postings.json, which are SAMPLE DATA (fictional companies)."""
import functools
import json
from pathlib import Path

from scoring import fit_without_semantic

DATA = Path(__file__).parent / "data"


@functools.lru_cache(maxsize=1)
def load_roles():
    """Role profiles (name, family, required/preferred skills, ...). Loaded once."""
    return json.loads((DATA / "roles.json").read_text(encoding="utf-8"))["roles"]


@functools.lru_cache(maxsize=1)
def load_postings():
    """Sample company openings. Loaded once."""
    return json.loads((DATA / "postings.json").read_text(encoding="utf-8"))["postings"]


def resume_from_parsed(parsed):
    """Adapt ner.parse_resume() output to the small dict the fit function needs (used when no database is involved)."""
    return {"skills": parsed["skills"], "total_years": parsed["experience"]["total_years"], "education": parsed["education"]}


def _job(entry):
    """Shape a role or posting like a parsed job description."""
    return {"required_skills": entry["required_skills"], "preferred_skills": entry["preferred_skills"],
            "min_years": entry.get("min_years", 0), "degree_levels": entry.get("degree_levels", []), "fields": entry.get("fields", [])}


def _summary(entry, fit):
    sk = fit["skill"]
    return {"percent": fit["percent"], "final": fit["final"],
            "matched_required": sk["matched_required"], "missing_required": sk["missing_required"],
            "matched_preferred": sk["matched_preferred"], "missing_preferred": sk["missing_preferred"],
            "experience": fit["requirement"]["detail"].get("experience")}


def recommend(resume, top_roles=3, top_postings=12, min_required_matches=2):
    """Rank every role by fit, keep the best few, then rank the sample openings for those roles.
    A role is only recommended if the resume matches at least `min_required_matches` of its required skills,
    so a resume with almost no relevant skills gets no recommendation instead of a misleading one."""
    scored = []
    for role in load_roles():
        fit = fit_without_semantic(resume, _job(role))
        matched = len(fit["skill"]["matched_required"])
        if matched >= min_required_matches:
            scored.append((fit["final"], matched, role, fit))
    scored.sort(key=lambda x: (-x[0], -x[1], x[2]["name"]))
    best = scored[:top_roles]
    roles = [{"name": r["name"], "family": r["family"], "description": r["description"], **_summary(r, f)} for _, _, r, f in best]

    wanted = {r["name"] for _, _, r, _ in best}
    posts = []
    for p in load_postings():
        if p["role"] in wanted:
            fit = fit_without_semantic(resume, _job(p))
            posts.append((fit["final"], len(fit["skill"]["matched_required"]), p, fit))
    posts.sort(key=lambda x: (-x[0], -x[1], x[2]["company"]))
    postings = [{"id": p["id"], "company": p["company"], "industry": p["industry"], "title": p["title"], "role": p["role"],
                 "level": p["level"], "city": p["city"], "mode": p["mode"], "min_years": p["min_years"], **_summary(p, f)}
                for _, _, p, f in posts[:top_postings]]
    return {"roles": roles, "postings": postings, "n_roles": len(load_roles()), "n_postings": len(load_postings())}
