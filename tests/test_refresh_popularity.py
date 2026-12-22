import json
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, UTC, timedelta
from pathlib import Path
from unittest.mock import patch, Mock

from scripts.github_popularity import FetchError, Measurement
from scripts.popularity import SOURCES
from scripts.refresh_popularity import build_index, check, install, publish, refresh

NOW = datetime(2026, 12, 13, 4, tzinfo=UTC)
STAMP = "2026-12-13T04:00:00Z"


def samples(n):
    return {f"a/r{i}": Measurement(str(i), f"a/r{i}", i, 0, None, STAMP) for i in range(n)}


class RefreshTests(unittest.TestCase):
    def test_stale(self):
        results = samples(10)
        previous, _ = build_index(results, results, None, NOW)
        previous["aliases"]["old/r"] = "a/r1"
        del results["a/r1"]
        results["old/r"] = FetchError("network")
        original = results.copy()
        for days in (2, 7, 8):
            stamp = (NOW + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
            results = {k: replace(v, observed_at=stamp) if isinstance(v, Measurement) else v
                       for k, v in original.items()}
            doc, report = build_index(results, results, previous, NOW + timedelta(days=days))
            self.assertEqual(report["stale"], int(days <= 7))
            if days <= 7:
                self.assertEqual(doc["repositories"]["a/r1"]["observedAt"], STAMP)
                self.assertEqual(doc["aliases"]["old/r"], "a/r1")
            else:
                self.assertNotIn("a/r1", doc["repositories"])
        results = original
        results["old/r"] = FetchError("private")
        doc, _ = build_index(results, results, previous, NOW)
        self.assertNotIn("a/r1", doc["repositories"])

    def test_alias_once(self):
        results = samples(2)
        results["old/r"] = results["a/r1"]
        doc, report = build_index(results, results, None, NOW)
        self.assertEqual(len(doc["repositories"]), 2)
        self.assertEqual(doc["aliases"], {"old/r": "a/r1"})
        self.assertEqual(report["fresh"], 3)

    def test_outage(self):
        with self.assertRaises(ValueError):
            build_index(samples(100), samples(89), None, NOW)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for src in SOURCES:
            path = self.root / src
            path.parent.mkdir(exist_ok=True)
            path.write_text('{"firmwares":[{"repo":"demo/alpha"}]}')
        self.pages = json.loads(Path("tests/fixtures/github-popularity/pages.json").read_text())
        self.index = self.root / "popularity.json"
        self.history = self.root / "history/popularity"

    def run_refresh(self, dry=False):
        with patch("scripts.github_popularity.timestamp", return_value=STAMP):
            return refresh(self.root, Mock(side_effect=self.pages), lambda: NOW, dry)

    def test_daily_history(self):
        self.history.mkdir(parents=True)
        for name in ("2026-11-12.json", "2026-11-13.json", "notes.json"):
            (self.history / name).write_text("{}")
        self.run_refresh()
        original = self.index.read_bytes()
        self.run_refresh()
        self.assertEqual(self.index.read_bytes(), original)
        self.assertEqual(sorted(p.name for p in self.history.iterdir()),
                         ["2026-11-13.json", "2026-12-13.json", "notes.json"])
        row = json.loads((self.history / "2026-12-13.json").read_text())["demo/alpha"]
        self.assertEqual(row["nodeId"], "R")
        self.assertEqual(row["downloads"], 10)
        check(self.index)

    def test_dry_and_failed_refresh(self):
        self.run_refresh(True)
        self.assertFalse(self.index.exists())
        self.assertFalse(self.history.exists())
        candidate = (self.root / ".cache/popularity/popularity.json").read_bytes()
        self.run_refresh()
        before = {p: p.read_bytes() for p in [self.index, *self.history.iterdir()]}
        self.assertEqual(before[self.index], candidate)
        self.pages[-1]["errors"] = [{"path": ["node"]}]
        with self.assertRaises(ValueError):
            self.run_refresh()
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)

    def test_artifact(self):
        self.run_refresh()
        bundle = self.root / ".cache/popularity/bundle"
        original = self.index.read_bytes()
        self.index.unlink()
        install(self.root, bundle)
        self.assertEqual(self.index.read_bytes(), original)
        self.index.unlink()
        (bundle / "history.json").write_text("{}")
        with self.assertRaises(ValueError):
            install(self.root, bundle)
        self.assertFalse(self.index.exists())

    def test_artifact_publishes_to_changed_main_without_replacing_newer_snapshot(self):
        self.run_refresh()
        bundle = self.root / ".cache/popularity/bundle"
        original = self.index.read_bytes()
        self.index.unlink()
        destination = self.root / "current-main"
        destination.mkdir()
        catalog = destination / SOURCES[0]
        catalog.parent.mkdir(parents=True, exist_ok=True)
        changed_catalog = '{"firmwares":[{"repo":"other/new"}]}'
        catalog.write_text(changed_catalog)

        install(self.root, bundle, destination)
        current = destination / "popularity.json"
        self.assertEqual(current.read_bytes(), original)
        self.assertEqual(catalog.read_text(), changed_catalog)
        self.assertFalse(self.index.exists())

        newer = check(current)
        newer["updated"] = "2026-12-13T04:01:00Z"
        publish(destination, newer, {})
        install(self.root, bundle, destination)
        self.assertEqual(check(current), newer)
        self.assertEqual(
            (destination / "history/popularity/2026-12-13.json").read_text().strip(), "{}")

    def test_schema_failure_preserves_history(self):
        self.run_refresh()
        before = {p: p.read_bytes() for p in [self.index, *self.history.iterdir()]}
        self.pages[0]["data"]["r0"]["nameWithOwner"] = "demo/.."
        with self.assertRaises(ValueError):
            self.run_refresh()
        for path, data in before.items():
            self.assertEqual(path.read_bytes(), data)

    def test_stale_not_in_history(self):
        from scripts.refresh_popularity import daily_history
        results = samples(10)
        previous, _ = build_index(results, results, None, NOW)
        results["a/r1"] = FetchError("network")
        results["a/r2"] = replace(results["a/r2"], stars=0)
        doc, _ = build_index(results, results, previous, NOW)
        self.assertNotEqual(doc["repositories"]["a/r1"]["score"],
                            previous["repositories"]["a/r1"]["score"])
        self.assertNotIn("a/r1", daily_history(results, results))
