"""Exact citation verification, not semantic entailment."""
from dataclasses import dataclass
from hashlib import sha256
import unicodedata


@dataclass(frozen=True)
class Document:
    source_id: str
    text: str

    @property
    def digest(self) -> str:
        return sha256(self.text.encode('utf-8')).hexdigest()


@dataclass(frozen=True)
class Citation:
    source_id: str
    digest: str
    start: int
    end: int
    quote: str


def verify(citation: Citation, documents: dict[str, Document]) -> list[str]:
    """Verify SHA-256 snapshot and Python-code-point half-open span, in that order."""
    doc = documents.get(citation.source_id)
    if doc is None:
        return ['unknown_source']
    if doc.source_id != citation.source_id:
        return ['source_id_mismatch']
    if doc.digest != citation.digest:
        return ['snapshot_mismatch']
    if (type(citation.start) is not int or type(citation.end) is not int
            or not 0 <= citation.start < citation.end <= len(doc.text)):
        return ['invalid_span']
    if doc.text[citation.start:citation.end] != citation.quote:
        return ['quote_mismatch']
    return []


def locate(doc: Document, quote: str) -> list[Citation]:
    """Return all exact matches including overlapping ones; never guess ambiguous spans."""
    if not quote:
        raise ValueError('quote must not be empty')
    results = []
    start = doc.text.find(quote)
    while start != -1:
        results.append(Citation(doc.source_id, doc.digest, start, start + len(quote), quote))
        start = doc.text.find(quote, start + 1)
    return results


def normalization_warning(text: str) -> bool:
    return unicodedata.normalize('NFC', text) != text
