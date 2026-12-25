import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import build_site
from scripts.popularity import SOURCES
from scripts.refresh_popularity import refresh


class SiteTests(unittest.TestCase):
    def test_english_site_and_legacy_language_links(self):
        with tempfile.TemporaryDirectory() as output, patch.object(build_site, "OUT", Path(output)):
            build_site.build()
            for lang in ("", "en", "pl", "zh-CN"):
                html = (Path(output) / lang / "index.html").read_text()
                prefix = "../" if lang else ""
                with self.subTest(lang=lang):
                    self.assertIn('<html lang="en">', html)
                    self.assertIn("Recommended firmware releases", html)
                    self.assertIn('href="https://ekim-pl.github.io/solfeggio-fm1/">SOL-1</a></span> · No recommended download', html)
                    self.assertIn(f'<link rel="canonical" href="{build_site.BASE}/">', html)
                    self.assertNotIn("hreflang", html)
                    self.assertNotIn('http-equiv="refresh"', html)
                    self.assertIn(f'data-preferred="{lang}"', html)
                    self.assertIn(f'src="{prefix}images/flasher-en.png"', html)
                    self.assertLess(html.index(f'src="{prefix}translate.js?'),
                                    html.index("https://cdn.gtranslate.net/widgets/latest/globe.js"))
                for url in ("https://mutant.cloud/catalog.json", prefix + "mutant/catalog.json",
                            "https://thefirmwarehub.com/",
                            "https://creativecommons.org/licenses/by/4.0/",
                            build_site.REPO + "/blob/main/LICENSE.md"):
                    with self.subTest(lang=lang, url=url):
                        self.assertIn(f'href="{url}"', html)
            self.assertTrue((Path(output) / "translate.js").is_file())
            self.assertEqual(["flasher-en.png"], [p.name for p in (Path(output) / "images").glob("flasher-*.png")])
            for feed in ("catalog.json", "tfh/catalog.json", "mutant/catalog.json", "third-party/catalog.json"):
                self.assertEqual((build_site.ROOT / feed).read_bytes(), (Path(output) / feed).read_bytes())

    def test_popularity_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("website", "assets", "catalogs", "official", "projects"):
                (root / name).symlink_to(build_site.ROOT / name, target_is_directory=True)
            for src in SOURCES:
                (root / src).parent.mkdir(exist_ok=True)
                (root / src).write_text('{"firmwares":[{"repo":"Demo/Alpha"}]}')
            pages = json.loads(Path("tests/fixtures/github-popularity/pages.json").read_text())
            stamp = "2026-12-13T04:00:00Z"
            output = root / "_site"
            with patch.object(build_site, "ROOT", root), patch.object(build_site, "OUT", output), \
                    patch("scripts.github_popularity.timestamp", return_value=stamp):
                def generate():
                    refresh(root, Mock(side_effect=pages), lambda: datetime.fromisoformat(stamp), False)
                    build_site.build()

                generate()
                original = (root / "popularity.json").read_bytes()
                self.assertEqual(original, (output / "popularity.json").read_bytes())
                self.assertFalse((output / "history").exists())
                generate()
                pages[-1]["errors"] = [{"path": ["node"]}]
                with self.assertRaises(ValueError):
                    generate()
                self.assertEqual(original, (root / "popularity.json").read_bytes())
                self.assertEqual(original, (output / "popularity.json").read_bytes())
