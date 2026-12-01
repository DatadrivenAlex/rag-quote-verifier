import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from quote_verifier import Document, locate, normalization_warning, verify


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.doc = Document('policy', 'A😀 café and cafe\u0301. A😀')
        self.docs = {'policy': self.doc}
        self.citation = locate(self.doc, 'A😀')[0]

    def test_valid_unicode_span(self):
        self.assertEqual(verify(self.citation, self.docs), [])
        self.assertEqual((self.citation.start, self.citation.end), (0, 2))

    def test_missing_source(self):
        self.assertEqual(verify(self.citation, {}), ['unknown_source'])

    def test_dictionary_key_and_source_mismatch(self):
        self.assertEqual(verify(self.citation, {'policy': Document('other', self.doc.text)}), ['source_id_mismatch'])

    def test_snapshot_changes_even_if_quote_remains(self):
        self.assertEqual(verify(self.citation, {'policy': Document('policy', self.doc.text + '!')}), ['snapshot_mismatch'])

    def test_invalid_ranges(self):
        for start, end in [(-1, 1), (0, 0), (0, 500), (True, 2), (3, 2)]:
            with self.subTest(start=start, end=end):
                self.assertEqual(verify(replace(self.citation, start=start, end=end), self.docs), ['invalid_span'])

    def test_wrong_quote(self):
        self.assertEqual(verify(replace(self.citation, quote='A'), self.docs), ['quote_mismatch'])

    def test_repeated_and_overlapping(self):
        self.assertEqual([c.start for c in locate(Document('d', 'aaa'), 'aa')], [0, 1])

    def test_empty_quote_rejected(self):
        with self.assertRaises(ValueError):
            locate(self.doc, '')

    def test_normalization_is_not_silently_changed(self):
        self.assertTrue(normalization_warning(self.doc.text))
        self.assertEqual(len(locate(self.doc, 'café')), 1)
        self.assertEqual(len(locate(self.doc, 'cafe\u0301')), 1)

    def test_cli_success_failure_and_empty(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            docs = root / 'docs.json'
            cites = root / 'cites.json'
            docs.write_text(json.dumps([{'source_id': 'policy', 'text': self.doc.text}]), encoding='utf8')
            cites.write_text(json.dumps([self.citation.__dict__]), encoding='utf8')
            cmd = [sys.executable, '-m', 'quote_verifier', str(docs), str(cites)]
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            cites.write_text(json.dumps([replace(self.citation, quote='wrong').__dict__]), encoding='utf8')
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
            cites.write_text('[]', encoding='utf8')
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
