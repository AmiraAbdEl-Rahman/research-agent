"""Keyword retrieval over the sample corpus.

Starter implementation: token-overlap ranking (title weighted x2).
Swap this module for embeddings + a vector DB (Qdrant/FAISS) in Session 3
— the rest of the graph only depends on `search()` returning Findings.
"""
import re
from pathlib import Path

from .state import Finding

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_docs.md"

AR_STOPWORDS = {
    "ما", "هو", "هي", "في", "من", "إلى", "على", "أن", "إن", "لا", "لم", "لن",
    "كيف", "متى", "أين", "هل", "بين", "عن", "مع", "بعد", "قبل", "عند", "أو",
    "ثم", "قد", "كان", "يكون", "هذا", "هذه", "ذلك", "التي", "الذي", "الذين",
    "كل", "أي", "و", "فى", "ايه", "ازاي", "ليه", "ال", "وال",
}

EN_STOPWORDS = {
    "what", "how", "when", "where", "is", "are", "the", "a", "an", "and",
    "or", "of", "to", "in", "for", "vs", "versus", "between", "difference",
    "should", "use", "each", "main", "uses", "limits", "challenges",
    "similarities", "differences",
}


def detect_lang(text: str) -> str:
    """'ar' if the text contains Arabic letters, else 'en'."""
    return "ar" if re.search(r"[\u0600-\u06FF]", text) else "en"


def tokenize(text: str) -> set[str]:
    # Strip tatweel (U+0640) so "الـ" becomes "ال" (a stopword).
    # \w matches Unicode letters but NOT punctuation, so "RAG؟" tokenizes
    # as "rag" — the earlier [\w\u0600-\u06FF] range wrongly kept "؟".
    text = text.replace("\u0640", "")
    tokens = set(re.findall(r"\w+", text.lower(), flags=re.UNICODE))
    return {t for t in tokens if t not in AR_STOPWORDS and t not in EN_STOPWORDS
            and len(t) > 1}


def load_docs() -> list[dict]:
    """Parse data/sample_docs.md into [{id, title, text, lang}]."""
    raw = DATA_PATH.read_text(encoding="utf-8")
    docs = []
    pattern = re.compile(
        r"## \[(DOC-\d+)\]\s*(.+?)\n(.*?)(?=\n## \[DOC-\d+\]|\Z)",
        re.DOTALL,
    )
    for m in pattern.finditer(raw):
        text = m.group(3).strip()
        docs.append({"id": m.group(1), "title": m.group(2).strip(),
                     "text": text, "lang": detect_lang(text)})
    return docs


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!؟])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def best_snippet(doc_text: str, query_tokens: set[str]) -> str:
    best, best_score = "", -1
    for sent in _sentences(doc_text):
        score = len(tokenize(sent) & query_tokens)
        if score > best_score:
            best, best_score = sent, score
    return best or _sentences(doc_text)[0]


def search(query: str, top_k: int = 2) -> list[Finding]:
    """Return the top_k docs for a query as Findings.

    The corpus is bilingual: an English query searches the English docs,
    an Arabic query searches the Arabic docs.
    """
    lang = detect_lang(query)
    docs = [d for d in load_docs() if d["lang"] == lang] or load_docs()
    query_tokens = tokenize(query)
    scored = []
    for doc in docs:
        title_tokens = tokenize(doc["title"])
        body_tokens = tokenize(doc["text"])
        score = 2 * len(query_tokens & title_tokens) + len(query_tokens & body_tokens)
        scored.append((score, doc))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    results = []
    for score, doc in scored[:top_k]:
        if score <= 0 and results:
            continue
        results.append({
            "sub_question": query,
            "doc_id": doc["id"],
            "doc_title": doc["title"],
            "snippet": best_snippet(doc["text"], query_tokens),
        })
    return results or [{
        "sub_question": query,
        "doc_id": scored[0][1]["id"],
        "doc_title": scored[0][1]["title"],
        "snippet": best_snippet(scored[0][1]["text"], query_tokens),
    }]
