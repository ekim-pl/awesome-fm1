import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from scripts.github_popularity import fetch_batch, FetchError


class GithubTests(unittest.TestCase):
    def setUp(self):
        self.pages = json.loads(Path("tests/fixtures/github-popularity/pages.json").read_text())
        self.first = self.pages[0]
        self.data = self.first["data"]
        self.releases = self.data["r0"]["releases"]

    def single(self):
        return fetch_batch(["demo/alpha"], Mock(side_effect=self.pages))["demo/alpha"]

    def test_all_pages(self):
        request = Mock(side_effect=self.pages)
        self.assertEqual(fetch_batch(["a/b"], request)["a/b"].downloads, 10)
        self.assertEqual([c.args[1] for c in request.call_args_list[1:]],
                         [{"id": "L", "after": "assets"}, {"id": "R", "after": "rel"}])

    def test_zero_vs_missing(self):
        assets = self.releases["nodes"][0]["releaseAssets"]
        assets["pageInfo"]["hasNextPage"] = False
        self.releases["pageInfo"]["hasNextPage"] = False
        assets["nodes"][0]["downloadCount"] = 0
        self.assertEqual(self.single().downloads, 0)
        assets["nodes"].pop(0)
        self.assertIsNone(self.single().downloads)

    def test_last_page_error(self):
        self.pages[-1]["errors"] = [{"path": ["node", "releases"]}]
        self.assertIsInstance(self.single(), FetchError)

    def test_cursor_loop(self):
        self.pages[1]["data"]["node"]["releaseAssets"]["pageInfo"].update(
            hasNextPage=True, endCursor="assets")
        self.assertIsInstance(self.single(), FetchError)

    def pair(self):
        self.releases["nodes"] = []
        self.releases["pageInfo"]["hasNextPage"] = False
        self.data["r1"] = self.data["r0"]
        return fetch_batch(["old/a", "demo/alpha"], Mock(return_value=self.first))

    def test_rename(self):
        old, new = self.pair().values()
        self.assertEqual(old.node_id, new.node_id)

    def test_partial_graphql_error(self):
        self.first["errors"] = [{"path": ["r0", "releases"]}]
        old, new = self.pair().values()
        self.assertIsInstance(old, FetchError)
        self.assertEqual(new.stars, 12)
        self.first["errors"] = [{"message": "failure"}]
        self.assertTrue(all(isinstance(x, FetchError) for x in self.pair().values()))

    def test_rate_limit(self):
        self.data["rateLimit"]["remaining"] = 0
        request = Mock(return_value=self.first)
        result = fetch_batch([f"a/r{i}" for i in range(21)], request)
        self.assertEqual(result["a/r20"].category, "rate_limit")
        self.assertEqual(request.call_count, 1)

    @patch("scripts.github_popularity.time.sleep")
    def test_retry(self, sleep):
        request = Mock(side_effect=[HTTPError("", 429, "", {"Retry-After": "5"}, None),
                                    TimeoutError(), TimeoutError()])
        self.assertIsInstance(fetch_batch(["a/b"], request)["a/b"], FetchError)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [5, 8])

    def test_incomplete_counters_and_private(self):
        for field, value in [("stargazerCount", None), ("forkCount", -1), ("id", 1)]:
            with self.subTest(field=field), patch.dict(self.data["r0"], {field: value}):
                self.assertIsInstance(self.single(), FetchError)
        self.data["r0"]["isPrivate"] = True
        self.assertEqual(self.single().category, "private")

    def test_malformed_page(self):
        self.pages[-1]["data"]["node"]["releases"]["nodes"] = [None]
        self.assertIsInstance(self.single(), FetchError)
