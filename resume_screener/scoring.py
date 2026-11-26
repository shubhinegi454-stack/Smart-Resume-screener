"""Stage 7: hybrid match score = skill match + requirement match + semantic match -> 1-10 stars.
Skill match drives the score because it is the explainable part; the embedding is one signal among three."""
from embedder import semantic_similarity
from skills import IMPLIES

WEIGHTS = {"skill": 0.5, "requirement": 0.2, "semantic": 0.3}
PREF_WEIGHT = 0.4          # a preferred skill counts 0.4x a required skill
# Calibration bands: raw cosine -> 0..1. Raw cosine sits in a narrow range, so it is stretched between
# (lo, hi) and clipped. THESE ARE STARTING GUESSES; tune them on hand-labelled resume/JD pairs.
BANDS = {"minilm": (0.20, 0.85), "bow": (0.05, 0.55)}
_RANK = {"diploma": 1, "bachelor": 2, "master": 3, "phd": 4}
_TECH = {"computer", "software", "information", "data", "ai", "artificial", "machine", "engineering",
         "statistics", "mathematics", "it", "cs", "ml", "applications", "technology"}


def skill_match(resume_skills, req, pref):
    """Weighted share of JD skills found in the resume. Returns None if the JD lists no skills."""
    have = set(resume_skills)
    for s in list(have):                       # MySQL implies SQL, MongoDB implies NoSQL, ...
        have.update(IMPLIES.get(s, []))
    mr, mp = [s for s in req if s in have], [s for s in pref if s in have]
    total = len(req) + PREF_WEIGHT * len(pref)
    return {
        "score": (len(mr) + PREF_WEIGHT * len(mp)) / total if total else None,
        "matched_required": mr, "missing_required": [s for s in req if s not in have],
        "matched_preferred": mp, "missing_preferred": [s for s in pref if s not in have],
    }


def _field_ok(resume_field, jd_fields):
    """Loose field check: direct text overlap, or both sides in the tech/CS family (so 'AI & DS' fits 'computer science')."""
    rf = (resume_field or "").lower()
    words = set(rf.replace("&", " ").replace("/", " ").split())
    for f in jd_fields:
        if f in rf or (rf and rf in f):
            return True
        if _TECH & set(f.split()) and _TECH & words:
            return True
    return False


def requirement_match(resume, job):
    """Average of experience-years, degree-level and field checks (only those the JD actually asks for)."""
    parts, detail = [], {}
    if job["min_years"]:
        r = min(1.0, (resume["total_years"] or 0) / job["min_years"])
        parts.append(r); detail["experience"] = {"have": resume["total_years"], "need": job["min_years"], "score": round(r, 2)}
    if job["degree_levels"]:
        best = max((_RANK[e["level"]] for e in resume["education"]), default=0)
        need = min(_RANK[l] for l in job["degree_levels"])
        d = 1.0 if best >= need else (0.5 if best == need - 1 and best > 0 else 0.0)
        parts.append(d); detail["degree"] = {"have_rank": best, "need_rank": need, "score": d}
    if job["fields"] and resume["education"]:
        ok = any(_field_ok(e["field"], job["fields"]) for e in resume["education"])
        parts.append(1.0 if ok else 0.0); detail["field"] = {"match": ok}
    return {"score": sum(parts) / len(parts) if parts else None, "detail": detail}


def calibrate(cosine, backend):
    """Stretch raw cosine over the backend's band so scores use the full 0-1 range."""
    lo, hi = BANDS[backend]
    return max(0.0, min(1.0, (cosine - lo) / (hi - lo)))


def score_match(resume, job, weights=None):
    """Compute all three signals, combine (missing signals are dropped and weights renormalized), map to stars."""
    w = dict(weights or WEIGHTS)
    sk = skill_match(resume["skills"], job["required_skills"], job["preferred_skills"])
    rq = requirement_match(resume, job)
    cos, backend = semantic_similarity(resume["anonymized_text"], job["jd_text"])
    sem = calibrate(cos, backend)
    comps = {"skill": sk["score"], "requirement": rq["score"], "semantic": sem}
    used = {k: v for k, v in comps.items() if v is not None}
    final = sum(w[k] * v for k, v in used.items()) / sum(w[k] for k in used)
    return {
        "skill": sk, "requirement": rq,
        "semantic": {"cosine": round(cos, 3), "calibrated": round(sem, 3), "backend": backend},
        "components": {k: (round(v, 3) if v is not None else None) for k, v in comps.items()},
        "final": round(final, 3), "stars": round(1 + 9 * final, 1),
    }


def fit_without_semantic(resume, job):
    """Fast, explainable fit used for role and opening recommendations: skill match + requirement match only
    (weights renormalized). No embedding is computed, so it is cheap enough to run over every role and posting."""
    sk = skill_match(resume["skills"], job["required_skills"], job["preferred_skills"])
    rq = requirement_match(resume, job)
    parts = {"skill": sk["score"], "requirement": rq["score"]}
    used = {k: v for k, v in parts.items() if v is not None}
    final = sum(WEIGHTS[k] * v for k, v in used.items()) / sum(WEIGHTS[k] for k in used) if used else 0.0
    return {"skill": sk, "requirement": rq, "final": round(final, 3), "percent": round(final * 100)}
