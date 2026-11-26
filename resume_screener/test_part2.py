"""Run: python test_part2.py  -> scores sample resumes against the sample JD and checks key behaviours."""
import json
from pathlib import Path
from pipeline import ingest
from storage import init_db
from matcher import evaluate

DB = "test2.db"
Path(DB).unlink(missing_ok=True)

rid, jid, _, _ = ingest("data/sample_resume.txt", "data/sample_jd.txt", "Backend Data Engineer", DB)
conn = init_db(DB)
good = evaluate(conn, rid, jid)
print(json.dumps({k: good[k] for k in ("components", "semantic", "final", "stars", "explanation", "flags")}, indent=1))

# weak (non-technical) resume must score clearly lower
rid2, _, _, _ = ingest("data/sample_resume_weak.txt", "data/sample_jd.txt", "Backend Data Engineer", DB)
weak = evaluate(conn, rid2, jid)
print("\nWEAK RESUME ->", weak["stars"], "stars | gaps:", weak["explanation"]["gaps"])

# fairness check: same resume, different college name => identical score
alt = Path("data/_alt_college.txt")
alt.write_text(Path("data/sample_resume.txt").read_text().replace("Northfield Institute of Technology", "Rural Government College"))
rid3, _, _, _ = ingest(str(alt), "data/sample_jd.txt", "Backend Data Engineer", DB)
swapped = evaluate(conn, rid3, jid)
alt.unlink()
print("\nCOLLEGE SWAP -> original:", good["stars"], "| swapped:", swapped["stars"])

assert 1 <= good["stars"] <= 10 and 1 <= weak["stars"] <= 10
assert good["stars"] > weak["stars"] + 2, "strong resume should clearly outscore weak one"
assert "Django" in good["skill"]["missing_required"]
assert good["stars"] == swapped["stars"], "college name must not affect the score"
assert any(f["rule"] == "unsupported_skills" for f in good["flags"])
assert any(f["rule"] == "overlap" for f in good["flags"])
print("\nALL CHECKS PASSED")
