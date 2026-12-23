import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("catalog", ROOT / "scripts/catalog.py")
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((ROOT / "catalogs/shrub.json").read_text())

    def test_same_product_is_not_a_duplicate_project(self):
        another = copy.deepcopy(self.sample)
        another["firmwares"][0]["id"] = "different-project"
        merged = catalog.combine([self.sample, another])
        self.assertEqual(2, len(merged["firmwares"]))

    def test_duplicate_project_ids_cannot_silently_overwrite(self):
        with self.assertRaises(ValueError):
            catalog.combine([self.sample, self.sample])

    def test_direct_download_needs_no_fake_github_repository(self):
        self.assertIsNone(self.sample["firmwares"][0]["repo"])
        catalog.validate(self.sample)

    def test_missing_or_invalid_hash_is_rejected(self):
        for replacement in [None, "not-a-hash"]:
            entry = self.sample["firmwares"][0]
            if replacement is None:
                entry.pop("sha256")
            else:
                entry["sha256"] = replacement
            with self.assertRaises(ValidationError):
                catalog.validate(self.sample)

    def test_unknown_upstream_fields_survive_aggregation(self):
        self.sample["firmwares"][0]["future-field"] = {"keep": True}
        self.assertEqual({"keep": True}, catalog.combine([self.sample])["firmwares"][0]["future-field"])

    def test_empty_full_catalog_is_valid(self):
        self.sample["firmwares"] = []
        self.assertEqual([], catalog.combine([self.sample])["firmwares"])

    def test_main_catalog_ignores_unverified_source_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "catalogs").mkdir()
            (root / "catalogs" / "shrub.json").write_text(json.dumps(self.sample))
            for name in ("mutant/catalog.json", "tfh/catalog.json", "third-party/catalog.json"):
                path = root / name
                path.parent.mkdir()
                path.write_text("not a valid catalog")
            with patch.object(catalog, "ROOT", root), patch("sys.argv", ["catalog.py"]):
                catalog.main()
            self.assertEqual(json.loads((root / "catalog.json").read_text()),
                             catalog.combine([self.sample]))
            with patch.object(catalog, "ROOT", root), patch("sys.argv", ["catalog.py", "--check"]):
                catalog.main()

    def test_default_feed_keeps_packages_from_all_sources_and_omits_web_only_installers(self):
        main = json.loads((ROOT / "catalog.json").read_text())
        rows = {row["id"]: row for row in main["firmwares"]}
        self.assertNotIn("teachie-beachie", rows)
        self.assertTrue(all(row["sha256"] and row["product"] for row in rows.values()))
        self.assertEqual("Matrix 6000", rows["matrix-6000"]["name"])
        self.assertIn("FM338", {row["name"] for row in rows.values()})
        self.assertTrue({"mutant", "tfh", "third-party"} <= {row.get("origin") for row in rows.values()})

        official = json.loads((ROOT / "official/mvave-open.json").read_text())
        for entry in official["firmwares"]:
            matching = [row for row in rows.values() if row["sha256"] == entry["sha256"]]
            self.assertEqual([entry["product"]], [row["product"] for row in matching])

    def test_newest_component_time_is_used_without_fabricating_freshness(self):
        self.sample["updated"] = "2026-11-14T00:00:00Z"
        other = {"updated": "2026-11-15T00:00:00Z", "firmwares": []}
        self.assertEqual(other["updated"], catalog.combine([self.sample, other])["updated"])

    def test_defaults_leave_only_hub_enabled(self):
        sources = json.loads((ROOT / "config/app-source-presets.json").read_text())["sources"]
        self.assertEqual(["firmwarehub"], [s["id"] for s in sources if s["enabledByDefault"]])
        self.assertGreaterEqual(sources[0]["minRefreshHours"], 24)
        self.assertNotIn("thefirmwarehub.com", sources[0]["packageHosts"])


if __name__ == "__main__":
    unittest.main()
