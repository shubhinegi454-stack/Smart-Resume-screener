"""Stage 3: strip identity signals so the score can't be influenced by them.
Removed: name, email, phone, links, gender cues, personal-detail lines, college names.
Kept: degree, field, graduation year, skills, experience, certifications.
(Photos are images, so text extraction never sees them.)"""
import re

_HEADINGS = re.compile(r"(?i)^(resume|curriculum vitae|cv|profile|summary|objective|education|skills|experience)$")
_PERSONAL_LINE = re.compile(
    r"(?im)^\s*(gender|sex|marital status|date of birth|dob|father'?s? name|mother'?s? name|religion|nationality)\s*[:\-].*$")
_TITLES = re.compile(r"\b(Mr|Mrs|Ms|Miss|Shri|Smt)\.?\s+")
_PRONOUNS = re.compile(r"(?i)\b(he|she|his|her|hers|him|himself|herself)\b")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_URL = re.compile(r"(?i)(?:https?://|www\.|(?:linkedin|github)\.com/)\S+")
_PHONE_CAND = re.compile(r"(?<![\w])\+?\d[\d\s().-]{8,}\d(?!\w)")
# "Xxx Yyy University/College/Institute/Academy" (same line only) or "University of Xxx"
_COLLEGE = re.compile(
    r"(?:(?:[A-Z][\w&.'-]*[ \t]+){0,5}(?:University|College|Institute(?: of (?:Technology|Management|Engineering))?|Academy)\b"
    r"|(?:University|Institute|College)[ \t]+of[ \t]+(?:[A-Z][\w&.'-]*[ \t]?){1,4})")


def extract_name(text):
    """Guess the candidate name from the first few lines (2-4 capitalized words, no digits/@).
    Needed so it can be kept for display only and then removed from the scored text."""
    for line in [l.strip() for l in text.split("\n") if l.strip()][:5]:
        words = line.split()
        if (2 <= len(words) <= 4 and not any(c.isdigit() or c in "@:/" for c in line)
                and all(w[0].isupper() and w.replace(".", "").replace("'", "").isalpha() for w in words)
                and not _HEADINGS.match(line)):
            return line
    return None


def _strip_phones(text):
    """Remove digit runs that look like phone numbers (10-13 digits). Date ranges have fewer digits."""
    def repl(m):
        n = len(re.sub(r"\D", "", m.group()))
        return "" if 10 <= n <= 13 else m.group()
    return _PHONE_CAND.sub(repl, text)


def anonymize(text, name=None):
    """Return (anonymized_text, counts_of_what_was_removed)."""
    removed = {}
    text, removed["college_mentions"] = _COLLEGE.subn("", text)      # before name removal on purpose
    text, removed["emails"] = _EMAIL.subn("", text)
    text, removed["urls"] = _URL.subn("", text)
    before = text
    text = _strip_phones(text)
    removed["phones"] = int(before != text)
    text, removed["personal_lines"] = _PERSONAL_LINE.subn("", text)
    text = _TITLES.sub("", text)
    text, removed["pronouns"] = _PRONOUNS.subn("they", text)
    if name:
        for part in [name] + [p for p in name.split() if len(p) >= 4]:
            text = re.sub(rf"(?i)\b{re.escape(part)}\b", "", text)
    text = re.sub(r"(?i)\b(e-?mail|phone|mobile|contact|linkedin|github)\s*:\s*(?=[|\n]|$)", "", text)  # empty labels
    text = re.sub(r"[ \t]*,(?:[ \t]*,)+", ",", text)                # tidy leftovers like ", ,"
    text = re.sub(r"(?m)^[ \t,|\-]+|[ \t,|\-]+$", "", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip(), removed
