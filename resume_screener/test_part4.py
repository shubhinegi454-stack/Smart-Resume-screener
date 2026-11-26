"""Run: python test_part4.py  -> checks the sample data and the career-suggestion feature."""
import io
import json
from pathlib import Path
from skills import CANONICAL, IMPLIES
from scoring import skill_match
from recommend import load_roles, load_postings, recommend, resume_from_parsed
from pipeline import process_resume
import app as appmod

roles, posts = load_roles(), load_postings()
canon = set(CANONICAL)

# --- sample data integrity
assert len(roles) >= 30 and len(posts) >= 120, "sample data should be large"
role_names = {r["name"] for r in roles}
assert len(role_names) == len(roles), "duplicate role names"
for r in roles + posts:
    assert set(r["required_skills"] + r["preferred_skills"]) <= canon, f"unknown skill in {r.get('name') or r.get('id')}"
assert {p["role"] for p in posts} <= role_names, "posting refers to unknown role"
assert len({(p["company"], p["role"]) for p in posts}) == len(posts), "duplicate company/role pair"
covered_roles = {s for r in roles for s in r["required_skills"] + r["preferred_skills"]}
covered_posts = {s for p in posts for s in p["required_skills"] + p["preferred_skills"]}
assert covered_roles == canon, f"roles miss skills: {sorted(canon - covered_roles)}"
assert covered_posts == canon, f"postings miss skills: {sorted(canon - covered_posts)}"
raw = json.loads(Path("data/postings.json").read_text(encoding="utf-8"))
assert "SAMPLE DATA" in raw["_note"], "postings must be labelled as sample data"
print(f"data ok: {len(roles)} roles, {len(posts)} openings, {len({p['company'] for p in posts})} fictional companies, all {len(canon)} skills covered")

# --- implication rule is one-directional
assert skill_match(["MySQL"], ["SQL"], [])["matched_required"] == ["SQL"]
assert skill_match(["SQL"], ["MySQL"], [])["matched_required"] == [], "SQL must not imply MySQL"

# --- recommendations behave sensibly
def top(skills, years=0, level="bachelor"):
    res = {"skills": skills, "total_years": years, "education": [{"degree": "BCA", "level": level, "field": "AI & DS", "grad_year": None, "ongoing": True}]}
    return recommend(res)
analyst = top(["Python", "Pandas", "NumPy", "Matplotlib", "MySQL", "NoSQL", "Power BI", "Excel"])
assert any("Analyst" in r["name"] for r in analyst["roles"][:2]), [r["name"] for r in analyst["roles"]]
java = top(["Java", "Spring Boot", "SQL", "REST API", "Git", "OOP"])
assert java["roles"][0]["name"] == "Java Backend Developer", java["roles"][0]["name"]
ml = top(["Python", "Machine Learning", "scikit-learn", "Pandas", "NumPy", "TensorFlow", "Git"])
assert any(r["family"] in ("AI and Machine Learning", "Data Science") for r in ml["roles"][:2])
devops = top(["Docker", "Kubernetes", "Linux", "Git", "AWS"])
assert devops["roles"][0]["name"] == "DevOps Engineer"
assert top(["Excel", "Communication"])["roles"] == [], "unrelated skills must give no recommendation"
for rec in (analyst, java, ml, devops):
    assert len(rec["roles"]) == 3 and rec["postings"], "expected 3 roles and some openings"
    assert {p["role"] for p in rec["postings"]} <= {r["name"] for r in rec["roles"]}
    assert all(rec["postings"][i]["percent"] >= rec["postings"][i + 1]["percent"] for i in range(len(rec["postings"]) - 1)), "openings must be sorted"
print("recommendations ok:", [r["name"] for r in analyst["roles"]])

# --- real resume files
r = process_resume("data/sample_resume.txt")
rec = recommend(resume_from_parsed(r["parsed"]))
assert rec["roles"], "sample resume should get recommendations"
assert process_resume("data/sample_resume_weak.txt") and recommend(resume_from_parsed(process_resume("data/sample_resume_weak.txt")["parsed"]))["roles"] == []

# --- web routes
Path(appmod.DB_PATH).unlink(missing_ok=True)
c = appmod.app.test_client()
resume = open("data/sample_resume.txt", "rb").read()
page = c.post("/recommend", data={"resume": (io.BytesIO(resume), "cv.txt")}, content_type="multipart/form-data")
html = page.get_data(as_text=True)
assert page.status_code == 200 and "Best-fit roles" in html and "Sample openings" in html and "fictional" in html
assert "Northfield" not in html, "college name must not appear"
assert c.post("/recommend", data={}, content_type="multipart/form-data").status_code == 400
assert c.post("/recommend", data={"resume": (io.BytesIO(b"x"), "cv.exe")}, content_type="multipart/form-data").status_code == 400
jd = open("data/sample_jd.txt").read()
res = c.post("/evaluate", data={"resume": (io.BytesIO(resume), "cv.txt"), "jd_text": jd}, content_type="multipart/form-data")
assert res.status_code == 200 and "Best-fit roles" in res.get_data(as_text=True) and "Sample openings" in res.get_data(as_text=True)
assert "Northfield" not in res.get_data(as_text=True)
assert "Career suggestions" in c.get("/").get_data(as_text=True)
Path(appmod.DB_PATH).unlink(missing_ok=True)
print("ALL CHECKS PASSED")
