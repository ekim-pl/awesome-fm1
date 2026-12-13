import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build_site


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
