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
    def test_pocket_player_bundle_does_not_supply_author_links_for_other_firmware(self):
        original = dict(id="386dx", name="386DX", author="seajaysec", site="https://386dx.linecross.ing/",
                        product="FM-1_386020000", size=609406,
                        sha256="2ba90c24c0586c7519bc524113a9727e43fec60dd3314ddc245179833871e059",
                        pkg="https://github.com/seajaysec/386-DX-FM1-KaraokeBot/releases/download/v2.0/386dx-2.0.fwsc")
        bundle = "https://github.com/slowphase/fm1-pocket-player/releases/download/pocket-packages/"
        copy = dict(original, id="fm1-pocket-player-386dx-2ba90c24", name="fm1-pocket-player (386dx-2ba90c24)",
                    author="slowphase", repo="slowphase/fm1-pocket-player", version="pocket-packages",
                    site="https://jakehandy.com/public/h1/simulator.html", pkg=bundle + "386dx-2ba90c24.fwsc")
        other = dict(copy, id="fm1-pocket-player-agtdeck-015036f7", name="fm1-pocket-player (agtdeck-015036f7)",
                     product="FM-1_24356", sha256="015036f7" + "0" * 56, pkg=bundle + "agtdeck-015036f7.fwsc")
        h1 = dict(id="h1", name="h1", author="jakehandy", site="https://jakehandy.com/h1",
                  product="FM-1_481000400", size=616099, sha256="e" * 64,
                  pkg="https://github.com/jakehandy/h1/releases/download/v0.4.0/h1-0.4.0.fwsc")
        rows = [copy, other, h1, original]
        index = package_index(dict(updated="2026-12-12", count=len(rows), firmwares=rows))
        self.assertEqual([h1, original], index["firmwares"])
        self.assertEqual(2, index["count"])

    def test_only_supported_packages_survive_and_counts_are_recomputed(self):
        products = ["FM-1_011", "SMK-37 Pro_001", "SMK-37 Elite_923", "MKE-P37_800",
                    "STARRYKEY37 PLAY_001", "Pocket AMP_123", "FM-1_Q03", "SMK-37 Pro_2b",
                    "SMK-37 Elite_12345678901234567", "SMK-37+VA_101", "FM-1_012"]
        rows = [dict(id=str(n), name="FM-1", product=product, sha256=f"{n:064x}", size=1200,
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
        self.assertEqual(len({row["sha256"] for row in data["firmwares"]}), data["count"])
        product = re.compile(r"(?:FM-1|SMK-37 Pro|SMK-37 Elite)_[0-9]{1,16}")
        for row in data["firmwares"] + ([data["stock"]] if "stock" in data else []):
            self.assertIsNotNone(product.fullmatch(row["product"]), row["product"])
            self.assertTrue(960 <= row["size"] <= 4194304)

    def test_duplicate_prefers_publisher_release_with_flasher_compatible_tag(self):
        mirror = dict(id="mirror", name="FM-1", product="FM-1_011", sha256="b" * 64,
                      size=1200, pkg="https://example.org/demo.fwsc")
        url = "https://github.com/alice/demo/releases/download/fm1%2Fv1.0/demo.fwsc"
        release = dict(mirror, id="release", repo="alice/demo", pkg=url)
        for rows in ([mirror, release], [release, mirror]):
            index = package_index(dict(updated="2026-12-29", count=2, firmwares=rows))
            self.assertEqual([dict(release, pkg=url.replace("%2F", "/"))], index["firmwares"])
            self.assertEqual(1, index["count"])
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            package_index(dict(updated="2026-12-29", count=2, firmwares=[mirror, dict(release, size=1300)]))

    def test_index_publishes_only_mutant_cloud_thumbnail_links(self):
        base = dict(name="FM-1", product="FM-1_011", sha256="b" * 64, size=1200,
                    pkg="https://example.org/demo.fwsc")
        rows = [
            dict(base, id="image", image="https://mutant.cloud/shots/demo.png?v=f42162b6"),
            dict(base, id="card", card="/shots/card.webp", image="/shots/demo.png"),
            dict(base, id="fallback", card="https://other.example/cover.png", image="/shots/demo.png"),
            dict(base, id="external", image="https://mutant.cloud.example/shots/demo.png"),
            dict(base, id="traversal", image="https://mutant.cloud/shots/%2e%2e/demo.png"),
            dict(base, id="malformed", image=["/shots/demo.png"]),
        ]
        for n, row in enumerate(rows):
            row["sha256"] = f"{n:064x}"
        index = package_index(dict(updated="2026-12-19", count=len(rows), firmwares=rows))
        self.assertEqual([row.get("card") for row in index["firmwares"]], [
            "https://mutant.cloud/shots/demo.png?v=f42162b6",
            "https://mutant.cloud/shots/card.webp",
            "https://mutant.cloud/shots/demo.png",
            None, None, None,
        ])
