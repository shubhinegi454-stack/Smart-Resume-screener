"""Run: python test_part3.py  -> exercises the Flask app with Flask's built-in test client (no browser needed)."""
import io
from pathlib import Path
import app as appmod

Path(appmod.DB_PATH).unlink(missing_ok=True)
c = appmod.app.test_client()
assert c.get("/").status_code == 200

resume = open("data/sample_resume.txt", "rb").read()
jd = open("data/sample_jd.txt").read()
r = c.post("/evaluate", data={"resume": (io.BytesIO(resume), "cv.txt"), "jd_text": jd, "title": "Backend Data Engineer"},
           content_type="multipart/form-data")
html = r.get_data(as_text=True)
assert r.status_code == 200 and "Score breakdown" in html and "Rohan Mehta" in html
assert "Missing required skills: Django" in html and "Suggested interview questions" in html
assert "Northfield" not in html, "college name must not appear anywhere"

# JD supplied as a file instead of pasted text
r2 = c.post("/evaluate", data={"resume": (io.BytesIO(resume), "cv.txt"), "jd_file": (io.BytesIO(jd.encode()), "jd.txt")},
            content_type="multipart/form-data")
assert r2.status_code == 200

# error handling
assert c.post("/evaluate", data={"jd_text": jd}, content_type="multipart/form-data").status_code == 400          # no resume
assert c.post("/evaluate", data={"resume": (io.BytesIO(b"x"), "cv.exe"), "jd_text": jd}, content_type="multipart/form-data").status_code == 400  # bad type
assert c.post("/evaluate", data={"resume": (io.BytesIO(resume), "cv.txt")}, content_type="multipart/form-data").status_code == 400  # no JD
Path(appmod.DB_PATH).unlink(missing_ok=True)
print("ALL CHECKS PASSED")
