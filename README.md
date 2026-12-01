# RAG Quote Verifier

An offline Python verifier for traceable quotations: does an answer's quoted span exactly match the cited immutable source snapshot? This small building block illustrates an explicit evidence contract for a RAG pipeline.

## How it works

Each `Citation` records a source ID, the SHA-256 of its UTF-8 text, a half-open `[start, end)` span in Python Unicode code points, and the quoted text. The verifier checks source identity, snapshot fingerprint, bounds and exact quote. The locator reports *all* exact occurrences, including overlapping matches; a downstream system must resolve ambiguity. It does not normalize or silently repair text. Source text must be the exact same decoded snapshot used when offsets were computed.

```python
from quote_verifier import Document, locate, verify

doc = Document('handbook-v1', 'Invoices are due within 30 days.')
[citation] = locate(doc, 'within 30 days')
assert verify(citation, {doc.source_id: doc}) == []
```

CLI: `python -m quote_verifier documents.json citations.json`. Documents are an array of `{"source_id": "...", "text": "..."}`; citations are an array of `{"source_id":"...", "digest":"<sha256>", "start":0, "end":3, "quote":"..."}`. The `locate` function generates valid citation objects from documents. Exit codes: 0 all valid, 1 at least one invalid, 2 malformed input. Run `python -m unittest discover -s tests -v`.

## Boundaries

Exact matching does not determine whether a quote supports a claim, whether a source is trustworthy, whether a citation is complete, or whether material has been omitted. SHA-256 here detects changed bytes; it does not authenticate source ownership. No LLM, vector database or retrieval implementation is included. UTF-16 offsets from browsers and UTF-8 byte offsets must be converted by the caller. Unicode normalization alters offsets and is not applied implicitly.

A runnable example: `python -m quote_verifier examples/documents.json examples/citations.json`.
