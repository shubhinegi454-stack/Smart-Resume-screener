"""Stretch goal: interview questions generated from the gaps and flags.
Template-based (no LLM, no API key), so it is predictable and works offline. Each question is tied to a
specific finding, which is the point: questions target THIS candidate's gaps."""


def generate_questions(result, resume, job, max_q=8):
    """Build up to max_q questions: missing required skills, unsupported skills, experience gap, timeline, one deep-dive."""
    q, sk = [], result["skill"]
    for s in sk["missing_required"][:3]:
        q.append(f"This role needs {s}, which isn't on your resume. Have you used it or something similar? "
                 f"If not, how would you get productive with it in your first month?")
    unsupported = [s for s in resume["skills_listed"] if s not in set(resume["skills_in_experience"])]
    for s in unsupported[:2]:
        q.append(f"You list {s} as a skill. Walk me through a specific task or project where you used it.")
    exp = result["requirement"]["detail"].get("experience")
    if exp and exp["have"] < exp["need"]:
        q.append(f"The role asks for {exp['need']} years of experience and your resume shows {exp['have']}. "
                 f"Which of your experiences is closest to the day-to-day work here?")
    if any(f["rule"] in ("overlap", "gap") for f in result["flags"]):
        q.append("Can you walk me through your timeline between roles, including anything that overlapped or any gaps?")
    if sk["matched_required"]:
        q.append(f"Describe the most complex thing you've built or solved with {sk['matched_required'][0]}.")
    return q[:max_q]
