import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shrub = load('shrub')
runner = load('update_publishers')


class ShrubTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'catalogs').mkdir()
        (self.root / 'docs').mkdir()
        self.path = self.root / 'catalogs/shrub.json'
        self.original = json.loads((ROOT / 'catalogs/shrub.json').read_text())
        self.path.write_text(json.dumps(self.original))
        (self.root / 'docs/verification.md').write_text('Evidence\n')
        self.meta = {'firmware': '2.00', 'date': '2026-11-16', 'commit': 'abc', 'dirty': False}
        self.installer = b'<a href="/editor/firmware/SHRUB.fwsc">Download</a>'

    def run_update(self, metadata=None, identity='FM-1_901'):
        meta = metadata or [self.meta, self.meta]
        responses = [json.dumps(meta[0]).encode(), self.installer, b'new package', json.dumps(meta[1]).encode()]
        with patch.object(shrub, 'ROOT', self.root), patch.object(shrub, 'fetch', side_effect=responses), patch.object(shrub, 'inspect', return_value=identity):
            shrub.main()

    def test_new_release_records_candidate(self):
        self.run_update()
        entry = json.loads(self.path.read_text())['firmwares'][0]
        self.assertEqual(entry['version'], '2.00')
        self.assertEqual(entry['size'], len(b'new package'))
        self.assertEqual(entry['chip'], 'unknown')
        self.assertIn(entry['sha256'], (self.root / 'docs/verification.md').read_text())

    def test_unexpected_identity_or_changed_metadata_does_not_write(self):
        for meta, identity in [([self.meta, self.meta], 'FM-1_999'), ([self.meta, dict(self.meta, commit='other')], 'FM-1_901')]:
            with self.assertRaises(ValueError):
                self.run_update(meta, identity)
            self.assertEqual(json.loads(self.path.read_text()), self.original)

    def test_changed_bytes_same_version_fails(self):
        self.meta['firmware'] = self.original['firmwares'][0]['version']
        with self.assertRaisesRegex(ValueError, 'without a version change'):
            self.run_update()
        self.assertEqual(json.loads(self.path.read_text()), self.original)

    def test_dirty_published_build_is_accepted(self):
        self.meta['dirty'] = True
        self.run_update()
        self.assertIn('dirty `True`', (self.root / 'docs/verification.md').read_text())

    def test_bad_package_rejected(self):
        with self.assertRaises(ValueError):
            shrub.inspect(bytes(960))


class RunnerTests(unittest.TestCase):
    def test_only_direct_catalog_with_matching_script_runs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'catalogs').mkdir()
            (root / 'scripts').mkdir()
            for name, entry in [('direct', {'pkg': 'https://example.com/a', 'repo': None}),
                                ('github', {'pkg': 'https://example.com/b', 'repo': 'a/b'}),
                                ('missing', {'pkg': 'https://example.com/c'})]:
                (root / 'catalogs' / (name + '.json')).write_text(json.dumps({'firmwares': [entry]}))
            for name in ('direct', 'github'):
                (root / 'scripts' / (name + '.py')).write_text('')
            with patch.object(runner, 'ROOT', root), patch.object(runner.subprocess, 'run') as run:
                runner.main()
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.args[0][1], str(root / 'scripts/direct.py'))

    def test_failure_stops_runner(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'catalogs').mkdir()
            (root / 'scripts').mkdir()
            (root / 'catalogs/a.json').write_text('{"firmwares": [{"pkg": "https://example.com"}]}')
            (root / 'scripts/a.py').write_text('raise SystemExit(1)')
            with patch.object(runner, 'ROOT', root), self.assertRaises(runner.subprocess.CalledProcessError):
                runner.main()


if __name__ == '__main__':
    unittest.main()
