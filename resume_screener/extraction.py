"""Stage 1: get raw text out of PDF / DOCX / TXT files."""
from pathlib import Path


def extract_text(path):
    """Dispatch on file extension and return raw text."""
    p = Path(path)
    ext = p.suffix.lower()
    if ext == ".pdf":
        return _read_pdf(p)
    if ext == ".docx":
        return _read_docx(p)
    if ext == ".txt":
        return p.read_text(encoding="utf-8", errors="ignore")
    raise ValueError(f"Unsupported file type: {ext}")


def _is_two_column(page):
    """Heuristic: almost no words cross the page midline, and both halves have text."""
    words = page.extract_words()
    if len(words) < 40:
        return False
    mid = page.width / 2
    crossing = sum(1 for w in words if w["x0"] < mid < w["x1"])
    left = sum(1 for w in words if w["x1"] <= mid)
    right = sum(1 for w in words if w["x0"] >= mid)
    n = len(words)
    return crossing / n < 0.02 and left / n > 0.2 and right / n > 0.2


def _read_pdf(p):
    """Read page by page; for two-column pages read left column then right.
    Without this, plain extraction interleaves the columns line by line."""
    import pdfplumber
    parts = []
    with pdfplumber.open(p) as pdf:
        for page in pdf.pages:
            if _is_two_column(page):
                mid = page.width / 2
                for box in ((0, 0, mid, page.height), (mid, 0, page.width, page.height)):
                    parts.append(page.crop(box).extract_text() or "")
            else:
                parts.append(page.extract_text() or "")
    return "\n".join(parts)


def _read_docx(p):
    """Read body paragraphs, then table cells (many resumes use tables for layout)."""
    import docx
    d = docx.Document(str(p))
    lines = [para.text for para in d.paragraphs]
    for table in d.tables:
        for row in table.rows:
            for cell in row.cells:
                lines.append(cell.text)
    return "\n".join(lines)
