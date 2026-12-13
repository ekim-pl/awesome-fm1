import json
import tempfile
import unittest
from pathlib import Path

from scripts import popularity as p

EXAMPLE = Path("tests/fixtures/popularity-v1.json")


class PopularityTests(unittest.TestCase):
    def test_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path, names in zip(("catalog.json", "tfh/catalog.json", "mutant/catalog.json",
                                    "third-party/catalog.json"),
                                   (["Demo/Alpha", "demo/ALPHA"], ["https://github.com/demo/Alpha.git"],
                                    ["", "x/.."], ["https://author.org/demo/alpha"])):
                (root / path).parent.mkdir(exist_ok=True)
                (root / path).write_text(json.dumps({"firmwares": [{"repo": n} for n in names]}))
            self.assertEqual(p.collect_repos(root), ["demo/alpha"])
            (root / path).write_text("{}")
            with self.assertRaises(ValueError):
                p.collect_repos(root)

    def test_schema(self):
        p.validate_index(json.loads(EXAMPLE.read_text()))
        for change in ({"stars": -1}, {"score": 101}, {"downloads": 2**63},
                       {"forks": 1.0}, {"observedAt": "2026-02-30T00:00:00Z"},
                       {"observedAt": "2027-01-01T00:00:00Z"}):
            doc = json.loads(EXAMPLE.read_text())
            doc["repositories"]["demo/alpha"].update(change)
            with self.assertRaises(ValueError):
                p.validate_index(doc)
        for change in ({"aliases": {"a/b": "missing/key"}}, {"aliases": {"demo/beta": "demo/alpha"}},
                       {"aliases": {"a/..": "demo/alpha"}}, {"repositories": {}},
                       {"extra": "x" * 2097152}, {"algorithmVersion": 2}):
            with self.assertRaises(ValueError):
                p.validate_index(json.loads(EXAMPLE.read_text()) | change)

    def test_midrank(self):
        values = dict(enumerate([0, 2, 2, 6, None]))
        self.assertEqual(p.percentiles(values), dict(enumerate([0, 50, 50, 100, None])))
        self.assertEqual(p.percentiles({"a": 3}), {"a": 100})

    def test_no_positives(self):
        for value in (0, None):
            values = dict.fromkeys("ab", value)
            self.assertEqual(p.percentiles(values), values)

    def test_example_scores(self):
        rows = json.loads(EXAMPLE.read_text())["repositories"]
        expected = {"demo/alpha": 60.0, "demo/beta": 37.5}
        self.assertEqual(p.score_repos(rows), expected)
        self.assertEqual(p.score_repos(dict(reversed(rows.items()))), expected)

    def test_half_up(self):
        rows = {i: dict(stars=i, forks=0, downloads=0) for i in range(1, 21)}
        self.assertEqual(p.score_repos(rows)[1], 2.3)
