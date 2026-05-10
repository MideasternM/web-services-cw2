"""Boolean AND search, phrase search, and TF-IDF ranking for inverted index."""

import re

from src.indexer import stem, compute_tfidf

# Word tokenization pattern matching src.indexer.tokenize
_WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?", re.IGNORECASE)
_QUOTED_PHRASE_RE = re.compile(r'"([^"]*)"')


def _tokenize_query(text: str) -> list[str]:
    """Extract words and stem them, handling punctuation."""
    return [stem(m.group(0).lower()) for m in _WORD_RE.finditer(text)]


def find(index: dict, query: str) -> list[tuple[str, float]]:
    """Boolean AND search with TF-IDF ranking.

    Parses the query, extracting both quoted phrases and unquoted words.
    All terms (from both quoted and unquoted parts) are AND-ed together.
    Documents are scored by the sum of their per-term TF-IDF scores and
    returned sorted descending.

    Returns:
        list of (url, score) tuples, empty when no match.
    """
    if not query.strip():
        return []

    # Extract quoted phrases
    phrases = _QUOTED_PHRASE_RE.findall(query)
    remaining = _QUOTED_PHRASE_RE.sub(" ", query)

    # Collect all stemmed terms from both unquoted words and quoted phrases
    terms = _tokenize_query(remaining)
    for phrase in phrases:
        terms.extend(_tokenize_query(phrase))

    if not terms:
        return []

    inverted = index["index"]
    doc_ids = index["documents"]

    # If any term is unknown there can be no match
    for term in terms:
        if term not in inverted:
            return []

    # Intersect document sets for all terms (Boolean AND)
    result_docs: set[str] | None = None
    for term in terms:
        term_docs = set(inverted[term].keys())
        if result_docs is None:
            result_docs = term_docs
        else:
            result_docs &= term_docs

    if not result_docs:
        return []

    # Score matching documents by sum of TF-IDF
    tfidf = compute_tfidf(index)
    scores: dict[str, float] = {}
    for doc_id in result_docs:
        scores[doc_id] = sum(
            tfidf.get(term, {}).get(doc_id, 0.0) for term in terms
        )

    # Sort descending by score, then by doc_id for stability
    sorted_docs = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    return [(doc_ids[did], score) for did, score in sorted_docs]


def find_phrase(index: dict, phrase: str) -> set[str]:
    """Find documents containing the exact phrase (adjacent words in order).

    For multi-word phrases, each word must appear at consecutive positions
    in the document.  Single-word phrases match any document containing that
    word.

    Returns:
        set of doc_id strings.
    """
    terms = _tokenize_query(phrase)
    if not terms:
        return set()

    inverted = index["index"]

    # If any term is missing there can be no match
    for term in terms:
        if term not in inverted:
            return set()

    # Single word -- every document containing the word matches
    if len(terms) == 1:
        return set(inverted[terms[0]].keys())

    # Multi-word phrase: check positional adjacency
    result: set[str] = set()

    first_term_docs = set(inverted[terms[0]].keys())
    for doc_id in first_term_docs:
        # Skip documents missing any subsequent term
        if not all(doc_id in inverted[term] for term in terms[1:]):
            continue

        # Build position sets for O(1) adjacency checks
        pos_sets = [
            set(inverted[term][doc_id]["positions"]) for term in terms
        ]

        # For each position of term[0], check that term[i] is at pos+i
        for start_pos in pos_sets[0]:
            if all(
                (start_pos + i) in pos_sets[i] for i in range(1, len(terms))
            ):
                result.add(doc_id)
                break  # One match per document is sufficient

    return result


def print_index_entry(index: dict, word: str) -> str:
    """Format a human-readable index entry for *word*.

    Returns a multi-line string with per-document frequency and position
    information, or a message indicating the word was not found.
    """
    inverted = index["index"]
    if word not in inverted:
        return f"'{word}' not found in index."

    lines: list[str] = [f"  {word}:"]
    for doc_id, info in inverted[word].items():
        url = index["documents"][doc_id]
        lines.append(
            f"    {url}: frequency: {info['freq']}, positions:"
            f" {info['positions']}"
        )

    return "\n".join(lines)
