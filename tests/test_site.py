import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import build_site


class SiteTests(unittest.TestCase):
    def test_external_catalog_and_license_links_in_each_language(self):
        with tempfile.TemporaryDirectory() as output, patch.object(build_site, "OUT", Path(output)):
            build_site.build()
            for lang in ("en", "pl", "zh-CN"):
                html = (Path(output) / lang / "index.html").read_text()
                for url in ("https://mutant.cloud/catalog.json", "../mutant/catalog.json",
                            "https://thefirmwarehub.com/",
                            "https://creativecommons.org/licenses/by/4.0/",
                            build_site.REPO + "/blob/main/LICENSE.md"):
                    with self.subTest(lang=lang, url=url):
                        self.assertIn(f'href="{url}"', html)
            for feed in ("catalog.json", "tfh/catalog.json", "mutant/catalog.json", "third-party/catalog.json"):
                self.assertEqual((build_site.ROOT / feed).read_bytes(), (Path(output) / feed).read_bytes())
