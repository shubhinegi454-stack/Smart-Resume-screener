"""Run: python test_part1.py   -> prints parsed output and checks the key guarantees."""
import json
from pipeline import ingest
from storage import init_db, load_resume, load_job

rid, jid, r, j = ingest("data/sample_resume.txt", "data/sample_jd.txt", "Backend Data Engineer", "test.db")

print("NAME (display only):", r["name"])
print("REMOVED:", r["removed"])
print("\n--- ANONYMIZED RESUME ---\n" + r["anonymized_text"])
print("\n--- PARSED RESUME ---\n" + json.dumps(r["parsed"], indent=1))
print("\n--- PARSED JD ---\n" + json.dumps(j["parsed"], indent=1))

# guarantees
txt = r["anonymized_text"].lower()
assert "northfield" not in txt, "college name leaked"
assert "rohan" not in txt and "mehta" not in txt, "name leaked"
assert "@" not in txt and "98765" not in txt, "contact info leaked"
assert "male" not in txt and "gender" not in txt, "gender cue leaked"
assert r["parsed"]["education"][0]["level"] == "bachelor"
assert "JavaScript" in r["parsed"]["skills"], "JS synonym not normalized"
assert "Rust" not in j["parsed"]["required_skills"]
conn = init_db("test.db")
assert load_resume(conn, rid)["skills"] == r["parsed"]["skills"]
assert load_job(conn, jid)["required_skills"] == j["parsed"]["required_skills"]
print("\nALL CHECKS PASSED")
