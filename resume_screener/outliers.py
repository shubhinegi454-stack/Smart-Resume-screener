"""Stage 8b: rule-based outlier flags. These are prompts for a human to look closer, NOT accusations:
each rule has an innocent explanation, so every flag says what to check."""
from datetime import date


def _idx(iso):
    y, m = iso.split("-")
    return int(y) * 12 + int(m)


def find_outliers(resume, overlap_months=3, gap_months=12, grad_slack_years=3):
    """Apply the three agreed rules and return a list of {'rule', 'message'}."""
    flags = []
    # 1) listed skills with no supporting experience/project
    listed = resume["skills_listed"]
    unsupported = [s for s in listed if s not in set(resume["skills_in_experience"])]
    if len(unsupported) >= 3 and len(unsupported) / max(len(listed), 1) > 0.6:
        flags.append({"rule": "unsupported_skills", "message":
                      f"{len(unsupported)} of {len(listed)} listed skills never appear in experience or projects: "
                      + ", ".join(unsupported) + ". Worth asking about in an interview."})
    # 2) overlapping roles and 3) gaps between roles
    ps = sorted(resume["periods"], key=lambda p: _idx(p["start"]))
    for i, a in enumerate(ps):
        for b in ps[i + 1:]:
            ov = min(_idx(a["end"]), _idx(b["end"])) - max(_idx(a["start"]), _idx(b["start"])) + 1
            if ov > overlap_months:
                flags.append({"rule": "overlap", "message":
                              f"'{a['label']}' and '{b['label']}' overlap by {ov} months (may be legitimate part-time or concurrent work)."})
    for a, b in zip(ps, ps[1:]):
        gap = _idx(b["start"]) - _idx(a["end"]) - 1
        if gap > gap_months:
            flags.append({"rule": "gap", "message": f"{gap}-month gap between '{a['label']}' and '{b['label']}'."})
    # 4) experience that doesn't fit the graduation date (skipped while the degree is ongoing)
    done = [e for e in resume["education"] if e["grad_year"] and not e["ongoing"]]
    if done and resume["total_years"]:
        since = date.today().year - min(e["grad_year"] for e in done)
        if resume["total_years"] > since + grad_slack_years:
            flags.append({"rule": "experience_vs_graduation", "message":
                          f"{resume['total_years']} yrs of experience but graduated about {since} yrs ago "
                          f"(allowing {grad_slack_years} yrs for internships/work during study)."})
    return flags
