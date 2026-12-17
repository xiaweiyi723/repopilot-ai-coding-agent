import json
from pathlib import Path
import tempfile
import unittest

from experiments.compare_queries import ROOT, compare, expand, load_pairs, split_scripts
from repopilot.chunks import chunk_source


class QueryExperimentTests(unittest.TestCase):
    def test_boundaries_and_vocabulary(self):
        self.assertEqual(split_scripts("在哪里解析Python语法？").split(),
                         ["在哪里解析", "Python", "语法", "？"])
        self.assertEqual(expand("scan_repository and BM25"), "scan_repository and BM25")
        self.assertEqual(expand("函数和函数").split().count("function"), 1)

    def test_preserves_cases_and_reports_abstention(self):
        chunks = chunk_source("example.py", "def parse():\n    pass\n")
        cases = [{"id": "a", "question": "如何解析？", "answerable": True,
                  "path": "example.py", "symbol": "parse"},
                 {"id": "b", "question": "天气？", "answerable": False}]
        before = json.dumps(cases)
        runs = compare(iter(chunks), cases)
        self.assertEqual(json.dumps(cases), before)
        self.assertEqual(runs["raw"]["metrics"]["hit_at_k"], 0)
        self.assertEqual(runs["glossary"]["metrics"]["hit_at_k"], 1)
        self.assertEqual(runs["glossary"]["metrics"]["refusal_accuracy"], 1)

    def test_paired_data_shape(self):
        groups = load_pairs(ROOT / "experiments" / "paired-queries.jsonl")
        for group in groups.values():
            self.assertEqual(len(group), 12)
            self.assertEqual(sum(c["answerable"] for c in group), 10)

    def test_rejects_missing_partner_and_mismatched_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.jsonl"
            row = dict(id="one-en", question="test", answerable=True, path="a.py", symbol="foo")
            path.write_text(json.dumps(row), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing language"):
                load_pairs(path)
            other = dict(row, id="one-zh", symbol="bar")
            path.write_text(json.dumps(row) + "\n" + json.dumps(other), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Inconsistent labels"):
                load_pairs(path)
