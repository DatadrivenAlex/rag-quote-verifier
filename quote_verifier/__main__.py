import argparse
import json
from pathlib import Path
from . import Citation, Document, verify


def main():
    p = argparse.ArgumentParser(description='Verify exact RAG citations against a local JSON document snapshot')
    p.add_argument('documents', type=Path, help='JSON array of {source_id,text}')
    p.add_argument('citations', type=Path, help='JSON array of citation objects')
    args = p.parse_args()
    try:
        docs = [Document(**d) for d in json.loads(args.documents.read_text(encoding='utf-8'))]
        if len({d.source_id for d in docs}) != len(docs):
            raise ValueError('duplicate source ID')
        lookup = {d.source_id: d for d in docs}
        citations = [Citation(**c) for c in json.loads(args.citations.read_text(encoding='utf-8'))]
        if not citations:
            raise ValueError('citations cannot be empty')
        results = [{'citation': i, 'errors': verify(c, lookup)} for i, c in enumerate(citations)]
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        p.exit(2, f'Input error: {exc}\n')
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return int(any(item['errors'] for item in results))


if __name__ == '__main__':
    raise SystemExit(main())
