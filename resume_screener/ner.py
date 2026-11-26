"""Stage 4-5: structured parsing (NER + rules) and normalization.
Skills  -> spaCy EntityRuler over the skill dictionary (no model download needed).
Others  -> section splitting + regex, because education/experience follow predictable patterns."""
import re
from datetime import date
from functools import lru_cache

import spacy

from skills import all_patterns

# ---------- skills (spaCy EntityRuler) ----------
@lru_cache(maxsize=1)
def _nlp():
    """Blank English pipeline + EntityRuler. Case-insensitive phrase matching via LOWER."""
    nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler", config={"phrase_matcher_attr": "LOWER"})
    ruler.add_patterns([{"label": "SKILL", "pattern": s, "id": c} for s, c in all_patterns()])
    return nlp


def find_skills(text):
    """Return canonical skills found in text, in order of first appearance, no duplicates."""
    out = []
    for ent in _nlp()(text).ents:
        if ent.label_ == "SKILL" and ent.ent_id_ not in out:
            out.append(ent.ent_id_)
    return out


# ---------- sections ----------
_SECTION_PATTERNS = {
    "skills": r"(?:technical |key |core )?skills|core competencies|technologies|tech stack",
    "education": r"education|academics?|academic (?:background|qualifications?)",
    "experience": r"(?:work |professional )?experience|employment(?: history)?|internships?",
    "projects": r"(?:academic |personal )?projects?",
    "certifications": r"certifications?|licenses|courses|achievements",
    "summary": r"summary|profile|objective|about me",
}


def split_sections(text):
    """Split resume text into {section_name: text} using heading lines. Text before any heading is 'header'."""
    sections, current, buf = {}, "header", []
    for line in text.split("\n"):
        head = re.sub(r"^[#\s]+|[:\s]+$", "", line)
        hit = next((n for n, p in _SECTION_PATTERNS.items()
                    if len(head) < 40 and re.fullmatch(p, head, re.I)), None)
        if hit:
            sections[current] = "\n".join(buf)
            current, buf = hit, []
        else:
            buf.append(line)
    sections[current] = "\n".join(buf)
    return sections


# ---------- education ----------
_DEGREES = {
    "bachelor": ["B.Tech", "BTech", "B.E", "BE", "BCA", "B.Sc", "BSc", "BBA", "B.Com", "Bachelor"],
    "master": ["M.Tech", "MTech", "M.E", "MCA", "M.Sc", "MSc", "MBA", "Master"],
    "phd": ["Ph.D", "PhD", "Doctorate"],
    "diploma": ["Diploma"],
}
_LEVEL_OF = {d: lvl for lvl, ds in _DEGREES.items() for d in ds}
# case-sensitive on purpose: avoids matching the word "be" or "me"
_DEGREE_RE = re.compile(
    r"(?<![A-Za-z])(" + "|".join(re.escape(d) for d in sorted(_LEVEL_OF, key=len, reverse=True)) + r")(?![A-Za-z])")
_FIELD_RE = re.compile(r"^\s*(?:\(([^)]+)\)|(?:in|of)\s+([A-Za-z&/ ]+?))\s*(?:[,|\-\u2013(]|\d|$)")


def parse_education(text):
    """Find degree level, field, and graduation year. Ongoing degrees ('Present') get grad_year=None."""
    lines = [l for l in text.split("\n") if l.strip()]
    out = []
    for i, line in enumerate(lines):
        m = _DEGREE_RE.search(line)
        if not m:
            continue
        field_m = _FIELD_RE.match(line[m.end():])
        field = (field_m.group(1) or field_m.group(2)).strip() if field_m else None
        window = " ".join(lines[i:i + 2])
        years = [int(y) for y in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", window)]
        ongoing = bool(re.search(r"(?i)present|current|ongoing|pursuing", window))
        out.append({"degree": m.group(1), "level": _LEVEL_OF[m.group(1)], "field": field,
                    "grad_year": None if ongoing else (max(years) if years else None), "ongoing": ongoing})
    return out


# ---------- experience ----------
_MON = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_DATE = r"(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{1,2}/\d{4}|\d{4})"
_RANGE_RE = re.compile(rf"({_DATE})\s*(?:-|\u2013|\u2014|to)\s*({_DATE}|Present|Current|Now|Ongoing)", re.I)


def _to_month_index(s, is_end):
    """Convert a date string to a month counter (year*12+month). Bare years: start=Jan, end=Dec."""
    if re.fullmatch(r"(?i)present|current|now|ongoing", s):
        t = date.today()
        return t.year * 12 + t.month
    m = re.match(r"(?i)([a-z]{3})[a-z]*\.?\s+(\d{4})", s)
    if m:
        return int(m.group(2)) * 12 + _MON[m.group(1).lower()]
    m = re.match(r"(\d{1,2})/(\d{4})", s)
    if m:
        return int(m.group(2)) * 12 + int(m.group(1))
    return int(s) * 12 + (12 if is_end else 1)


def _iso(idx):
    return f"{(idx - 1) // 12}-{(idx - 1) % 12 + 1:02d}"


def parse_experience(text):
    """Extract date ranges (job periods) and total years with overlaps merged.
    Periods are kept individually so Part 2 can detect overlaps and gaps."""
    periods = []
    for line in text.split("\n"):
        m = _RANGE_RE.search(line)
        if not m:
            continue
        s, e = _to_month_index(m.group(1), False), _to_month_index(m.group(2), True)
        if e < s:
            continue
        label = re.sub(r"^[\s,|\-\u2013(]+|[\s,|\-\u2013)]+$", "", line.replace(m.group(0), ""))
        periods.append({"label": label, "start": _iso(s), "end": _iso(e), "months": e - s + 1,
                        "_s": s, "_e": e})
    merged, last_end = 0, None
    for p in sorted(periods, key=lambda p: p["_s"]):          # union of intervals
        s = p["_s"] if last_end is None else max(p["_s"], last_end + 1)
        if p["_e"] >= s:
            merged += p["_e"] - s + 1
        last_end = p["_e"] if last_end is None else max(last_end, p["_e"])
    for p in periods:
        p.pop("_s"); p.pop("_e")
    return {"periods": periods, "total_years": round(merged / 12, 1)}


# ---------- resume ----------
def parse_resume(text):
    """Full structured parse of an (anonymized) resume.
    skills_listed = in the Skills section; skills_in_experience = used in experience/projects.
    Part 2 uses the difference for the 'skill with no supporting experience' flag."""
    sec = split_sections(text)
    certs = [re.sub(r"^[\s\-*]+", "", l).strip() for l in sec.get("certifications", "").split("\n")]
    return {
        "skills": find_skills(text),
        "skills_listed": find_skills(sec.get("skills", "")),
        "skills_in_experience": find_skills(sec.get("experience", "") + "\n" + sec.get("projects", "")),
        "education": parse_education(sec.get("education", "")),
        "experience": parse_experience(sec.get("experience", "")),
        "certifications": [c for c in certs if len(c) > 2],
    }


# ---------- job description ----------
_REQ_HEAD = re.compile(r"(?i)^[#\s]*(requirements?|required|must[- ]have|qualifications?|what you.ll need|responsibilities|skills)\b")
_PREF_HEAD = re.compile(r"(?i)^[#\s]*(preferred|nice[- ]to[- ]have|good[- ]to[- ]have|bonus|plus|desirable)")
_IGNORE_HEAD = re.compile(r"(?i)^[#\s]*(about|benefits|perks|what we offer|why join|company)")
_FIELDS = ["computer science", "information technology", "data science", "statistics", "mathematics",
           "engineering", "artificial intelligence", "computer applications"]


def parse_jd(text):
    """Split a JD into required vs preferred skills, min years of experience, degree level/field.
    Skills under 'About/Benefits' headings are ignored; required wins if a skill is in both lists."""
    mode, required, preferred, req_text = "required", [], [], []
    for line in text.split("\n"):
        if _PREF_HEAD.match(line):
            mode = "preferred"
        elif _IGNORE_HEAD.match(line):
            mode = "ignore"
        elif _REQ_HEAD.match(line):
            mode = "required"
        if mode == "ignore":
            continue
        # a line like "Nice to have: Docker" switches mode for that line too (handled above)
        target = preferred if mode == "preferred" else required
        for s in find_skills(line):
            if s not in target:
                target.append(s)
        if mode == "required":
            req_text.append(line)
    preferred = [s for s in preferred if s not in required]
    joined = "\n".join(req_text)
    years = [int(y) for l in text.split("\n") if re.search(r"(?i)experience", l)
             for y in re.findall(r"(\d+)\+?\s*(?:-\s*\d+\s*)?(?:years?|yrs?)", l)]
    levels = sorted({_LEVEL_OF[d] for d in _DEGREE_RE.findall(joined)} |
                    ({"bachelor"} if re.search(r"(?i)bachelor|degree", joined) else set()))
    return {
        "required_skills": required,
        "preferred_skills": preferred,
        "min_years": min(years) if years else 0,
        "degree_levels": levels,
        "fields": [f for f in _FIELDS if f in text.lower()],
    }
