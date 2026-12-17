"""Small offline RAG index for the Markdown files in knowledge/."""

from collections import Counter
from math import log
from pathlib import Path
import re

KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "knowledge"
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "of", "on", "or", "the", "their",
    "this", "to", "what", "when", "where", "which", "who", "with", "you", "your",
    "me", "my", "about", "tell", "please", "should", "would", "could", "does",
}


def _tokens(text):
    return [word for word in re.findall(r"[a-zA-Z0-9]+", text.lower()) if len(word) > 1 and word not in STOP_WORDS]


def _load_passages():
    passages = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ").title()
        source = "Student-authored reference"
        url = ""
        body_lines = []
        for line in raw.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("Source:"):
                source = line.partition(":")[2].strip()
            elif line.startswith("URLs:") or line.startswith("URL:"):
                url = line.partition(":")[2].strip()
            else:
                body_lines.append(line)
        sections = []
        current = []
        for line in body_lines:
            if line.startswith("## ") and current:
                sections.append("\n".join(current).strip())
                current = [line]
            else:
                current.append(line)
        if current:
            sections.append("\n".join(current).strip())
        for section in sections:
            cleaned = "\n".join(line for line in section.splitlines() if not line.startswith("Source type:" )).strip()
            if cleaned:
                passages.append({"title": title, "source": source, "url": url, "text": cleaned})
    return passages


PASSAGES = _load_passages()


def search(query, limit=3):
    """Return the highest-scoring local passages; [] means no useful lexical match."""
    query_tokens = _tokens(query)
    if not query_tokens:
        return []
    docs = [_tokens(item["text"] + " " + item["title"]) for item in PASSAGES]
    document_frequency = Counter(token for tokens in docs for token in set(tokens))
    total_docs = max(len(docs), 1)
    scored = []
    for passage, tokens in zip(PASSAGES, docs):
        counts = Counter(tokens)
        score = 0.0
        for token in set(query_tokens):
            frequency = counts.get(token, 0)
            if frequency:
                inverse_frequency = log(1 + (total_docs / (1 + document_frequency[token])))
                score += (1 + log(frequency)) * inverse_frequency
        if score > 0:
            scored.append((score, passage))
    scored.sort(key=lambda item: item[0], reverse=True)
    results = []
    for score, passage in scored[:limit]:
        results.append({
            "title": passage["title"],
            "source": passage["source"],
            "url": passage["url"],
            "text": passage["text"][:900],
            "score": round(score, 3),
        })
    return results
