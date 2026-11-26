"""Stage 8a: turn the numbers into strengths and gaps a human can read."""


def explain(result, resume, job):
    """Return {'strengths': [...], 'gaps': [...]} built from the skill and requirement breakdowns."""
    sk, det = result["skill"], result["requirement"]["detail"]
    strengths, gaps = [], []
    if sk["matched_required"]:
        strengths.append(f"Has {len(sk['matched_required'])} of {len(job['required_skills'])} required skills: "
                         + ", ".join(sk["matched_required"]))
    if sk["matched_preferred"]:
        strengths.append("Also covers preferred skills: " + ", ".join(sk["matched_preferred"]))
    if "experience" in det:
        e = det["experience"]
        (strengths if e["have"] >= e["need"] else gaps).append(
            f"Experience: {e['have']} yrs vs {e['need']} yrs required")
    if "degree" in det:
        (strengths if det["degree"]["score"] == 1 else gaps).append(
            "Degree level meets requirement" if det["degree"]["score"] == 1 else "Degree level below requirement")
    if "field" in det:
        (strengths if det["field"]["match"] else gaps).append(
            "Field of study fits" if det["field"]["match"] else "Field of study does not match the JD")
    if sk["missing_required"]:
        gaps.append("Missing required skills: " + ", ".join(sk["missing_required"]))
    if sk["missing_preferred"]:
        gaps.append("Missing preferred skills: " + ", ".join(sk["missing_preferred"]))
    return {"strengths": strengths, "gaps": gaps}
