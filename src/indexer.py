"""Inverted index with positional information and TF-IDF weighting.

Stores per-term, per-document frequency and position lists.
Supports JSON persistence and sublinear TF-IDF computation.
"""

import json
import math
import logging
import os
import re
from collections import defaultdict

logger = logging.getLogger(__name__)

_WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    """Return lowercased word tokens from *text*."""
    return [m.group(0).lower() for m in _WORD_RE.finditer(text)]


def stem(word: str) -> str:
    """Strip common English suffixes for conflation (suffix-stripping stemmer).

    Handles: plurals (-s, -ies, -sses), past tense (-ed), gerund (-ing),
    and derivational suffixes (-ly, -ment, -ness, -ity, -est, -er).
    """
    w = word.lower()

    # Step 1: plural / third-person singular forms
    if w.endswith("sses"):
        w = w[:-2]                     # caresses → caress
    elif w.endswith("ies"):
        w = w[:-3] + "y"               # stories → story
    elif w.endswith("ss"):
        pass                           # pass → pass (keep)
    elif w.endswith("s") and len(w) > 3:
        w = w[:-1]                     # words → word

    # Step 2: past tense & gerund
    if w.endswith("eed"):
        w = w[:-1]                     # agreed → agree
    elif w.endswith("ed") and len(w) > 4:
        w = w[:-2]                     # walked → walk
    elif w.endswith("ing") and len(w) >= 5:
        w = w[:-3]                     # being → be, running → runn

    # Step 3: derivational suffixes (first match wins)
    for suffix in ("ment", "ness", "ity", "est", "er", "ly"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            w = w[:-len(suffix)]
            break

    return w


def build_index(pages: dict[str, str]) -> dict:
    """Build a positional inverted index from {url: text_content}.

    Returns:
        {
            "documents": {"doc0": "url", ...},
            "total_docs": N,
            "index": {"term": {"doc0": {"freq": M, "positions": [...]}}}
        }
    """
    url_list = sorted(pages.keys())
    id_to_url = {f"doc{i}": url for i, url in enumerate(url_list)}
    url_to_id = {url: f"doc{i}" for i, url in enumerate(url_list)}
    inverted: dict[str, dict] = defaultdict(dict)

    for url, text in pages.items():
        doc_id = url_to_id[url]
        tokens = tokenize(text)
        term_positions: dict[str, list[int]] = defaultdict(list)
        for pos, tok in enumerate(tokens):
            term_positions[stem(tok)].append(pos)
        for term, pos_list in term_positions.items():
            inverted[term][doc_id] = {"freq": len(pos_list), "positions": pos_list}

    return {
        "documents": id_to_url,
        "total_docs": len(url_list),
        "index": dict(inverted),
    }


def save_index(index: dict, path: str) -> None:
    """Persist *index* to *path* as JSON."""
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=2, ensure_ascii=False)
    logger.info("Saved index to %s (%d docs, %d terms).",
                 path, index["total_docs"], len(index["index"]))


def load_index(path: str) -> dict | None:
    """Load an index from disk.  Returns None when the file is missing."""
    if not os.path.exists(path):
        logger.error("Index file %s not found.", path)
        return None
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def compute_tfidf(index: dict) -> dict[str, dict[str, float]]:
    """Compute TF-IDF scores for all terms in the index.

    Uses sublinear TF scaling: TF = 1 + ln(freq)
    IDF = ln(N / df) where N = total docs, df = document frequency.

    Returns:
        {term: {doc_id: float_score}}
    """
    N = index["total_docs"]
    if N == 0:
        return {}
    inverted = index["index"]
    tfidf: dict[str, dict[str, float]] = {}
    for term, postings in inverted.items():
        df = len(postings)
        idf = math.log(N / df) if df > 0 else 0.0
        tfidf[term] = {}
        for doc_id, info in postings.items():
            tf = 1.0 + math.log(info["freq"])
            tfidf[term][doc_id] = tf * idf
    return tfidf
