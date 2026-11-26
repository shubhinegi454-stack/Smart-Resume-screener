"""Stage 2: remove formatting noise so later stages see consistent text."""
import re
import unicodedata


def clean_text(text):
    """Normalize unicode, bullets, whitespace; drop page numbers and repeated lines."""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\u2022\u25cf\u25aa\u2023\u2043\uf0b7\u00b7]", "-", text)  # bullet glyphs
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", text)                      # control chars
    text = re.sub(r"[^\S\n]+", " ", text)                                      # collapse spaces
    out, seen = [], set()
    for line in (l.strip() for l in text.split("\n")):
        if re.fullmatch(r"(?i)page \d+( of \d+)?", line):                      # page numbers
            continue
        key = line.lower()
        if len(line) > 15 and key in seen:                                     # repeated headers/footers
            continue
        seen.add(key)
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
