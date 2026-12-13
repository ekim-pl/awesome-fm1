import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
    from refresh_mutant_cloud import package_index


class MutantProductTests(unittest.TestCase):
    def test_only_supported_packages_survive_and_counts_are_recomputed(self):
        products = ["FM-1_011", "SMK-37 Pro_001", "SMK-37 Elite_923", "MKE-P37_800",
                    "STARRYKEY37 PLAY_001", "Pocket AMP_123", "FM-1_Q03", "SMK-37 Pro_2b",
                    "SMK-37 Elite_12345678901234567", "SMK-37+VA_101", "FM-1_012"]
        rows = [dict(id=str(n), name="FM-1", product=product, sha256="b" * 64, size=1200,
                     pkg="https://example.org/demo.fwsc") for n, product in enumerate(products)]
        rows[-1]["size"] = 4194305
        data = dict(updated="2026-12-13", count=len(rows), firmwares=rows,
                    stock=dict(rows[3], source="https://example.org/stock"))
        index = package_index(data)
        self.assertEqual(products[:3], [row["product"] for row in index["firmwares"]])
        self.assertEqual(3, index["count"])
        self.assertNotIn("stock", index)
        with self.assertRaises(ValueError):
            package_index(dict(data, count=3))
        with self.assertRaises(ValueError):
            package_index(dict(data, count=1, firmwares=rows[3:4]))

    def test_published_index_matches_flasher_models(self):
        data = json.loads((ROOT / "mutant/catalog.json").read_text())
        self.assertEqual(len(data["firmwares"]), data["count"])
        product = re.compile(r"(?:FM-1|SMK-37 Pro|SMK-37 Elite)_[0-9]{1,16}")
        for row in data["firmwares"] + ([data["stock"]] if "stock" in data else []):
            self.assertIsNotNone(product.fullmatch(row["product"]), row["product"])
            self.assertTrue(960 <= row["size"] <= 4194304)
