"""Semantic similarity between resume text and JD text.
Uses sentence-transformers (all-MiniLM-L6-v2) if installed; otherwise falls back to a simple
bag-of-words cosine so the project still runs offline. The backend name is returned so the
score calibration band (scoring.BANDS) matches the backend that produced the number."""
import math
import os
import re
from collections import Counter

_STOP = set("a an and are as at be by for from has have in is it of on or that the to was were will with you your we our "
            "they their this these those their experience work working use using used build built".split())
_model, _tried = None, False


def _load_model():
    """Try to load the sentence-transformers model once. Returns None if unavailable."""
    global _model, _tried
    if _tried:
        return _model
    _tried = True
    if os.environ.get("SCREENER_FORCE_BOW") == "1":
        return None
    try:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")   # downloads ~90MB on first run
    except Exception:
        _model = None
    return _model


def _bow_cosine(a, b):
    """Cosine over word counts (stopwords removed)."""
    tok = lambda t: [w for w in re.findall(r"[a-z][a-z+#.]*", t.lower()) if w not in _STOP and len(w) > 1]
    ca, cb = Counter(tok(a)), Counter(tok(b))
    dot = sum(ca[w] * cb[w] for w in ca)
    na, nb = math.sqrt(sum(v * v for v in ca.values())), math.sqrt(sum(v * v for v in cb.values()))
    return dot / (na * nb) if na and nb else 0.0


def _chunks(text, size=120):
    """MiniLM only reads ~256 word-pieces, so long texts are split into chunks and averaged."""
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)] or [""]


def _embed(model, text):
    import numpy as np
    vecs = model.encode(_chunks(text), normalize_embeddings=True)
    mean = np.mean(vecs, axis=0)
    return mean / (np.linalg.norm(mean) or 1.0)


def semantic_similarity(resume_text, jd_text):
    """Return (cosine, backend_name)."""
    model = _load_model()
    if model is None:
        return _bow_cosine(resume_text, jd_text), "bow"
    import numpy as np
    return float(np.dot(_embed(model, resume_text), _embed(model, jd_text))), "minilm"
