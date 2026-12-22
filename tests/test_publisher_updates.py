from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from textwrap import dedent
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
        self.original['firmwares'][0]['version'] = '1.00'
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


class ImportBatchTests(unittest.TestCase):
    def test_bad_publisher_does_not_discard_successful_update(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        self.addCleanup(sys.path.remove, str(ROOT / 'scripts'))
        import import_publishers as importer

        index = importer.repository.build_index()
        config = importer.repository.read(ROOT / 'config/publishers.json')

        def observe(project, settings, observed_at, proposed):
            if project['id'] == 'choralroot':
                project['releases'].clear()
                raise ValueError('bad FWSC CRC')
            if project['id'] == 'sloop':
                old, artifact = importer.repository.recommended(project)
                release = deepcopy(old)
                release.update(id='v9.99', version='9.99')
                updated = release['artifacts'][0]
                updated.update(sha256='a' * 64, url=artifact['url'].replace(old['id'], 'v9.99'),
                               inspection={'checkedAt': observed_at, 'method': 'fwsc-structure-crc'})
                updated['upstream'].update(tag='v9.99', assetId='9999')
                proposed.append('9.99')
                importer.add_release(project, release)
                importer.select_release(project, release)

        with patch.object(importer, 'import_github', side_effect=observe):
            changed, results = importer.prepare(
                index, config, {'choralroot', 'sloop', 'snoop37-pro'}, '2099-01-01T00:00:00Z')
        self.assertEqual([project['id'] for project in changed], ['sloop'])
        self.assertEqual([row['status'] for row in results], ['rejected', 'updated', 'current'])
        self.assertIn('bad FWSC CRC', results[0]['reason'])
        self.assertEqual(results[1]['proposedVersion'], '9.99')
        importer.repository.validate(index)


class ExsMt4ImporterTests(unittest.TestCase):
    def test_publisher_update_preserves_release_history_and_rejects_bad_hash(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        self.addCleanup(sys.path.remove, str(ROOT / 'scripts'))
        import import_publishers as importer

        config = importer.repository.read(ROOT / 'config/publishers.json')
        project_id = 'exs-mt4'
        now = '2099-01-01T00:00:00Z'
        package = bytes(960)
        digest = hashlib.sha256(package).hexdigest()
        config[project_id]['productTransitions']['v1.0-p7731']['sha256'] = digest

        baseline = importer.repository.build_index()
        project = next(project for project in baseline['projects'] if project['id'] == project_id)
        # Exercise transitions from build 7728 even as the catalog recommends newer builds.
        original_release = next(release for release in project['releases'] if release['id'] == 'v1.0-p7728')
        project['releases'] = [original_release]
        importer.select_release(project, original_release)

        for build, product, payload, reason in [
            (7729, 'FM-1_928', package, None),
            (7731, 'FM-1_931', package, None),
            (7732, 'FM-1_931', package, 'Unexpected package identity'),
            (7729, 'FM-1_928', b'bad package', 'SHA-256 does not match'),
            (7727, 'FM-1_928', package, 'went backwards'),
            (7728, 'FM-1_928', package, 'Reviewed release asset changed'),
        ]:
            with self.subTest(build=build, reason=reason):
                index = deepcopy(baseline)
                html = (b'<title>EXS/MT4 V1.0 GOLD / Exsiderurgica</title>'
                        b'<script type="module" src="./flash.mjs?v=new"></script>')
                script = (f"const SHA='{digest}';\n"
                          f"const NAME='EXS_MT4_P{build}_V1_GOLD.fwsc';").encode()
                responses = {'.fwsc': payload, '/': html, '?v=new': script}

                def fetch(url, hosts, limit, accept):
                    return next(data for ending, data in responses.items() if url.endswith(ending))

                with patch.object(importer, 'fetch_publisher_page', side_effect=fetch), \
                        patch.object(importer.shrub, 'inspect', return_value=product):
                    changed, results = importer.prepare(index, config, {project_id}, now)

                if reason is None:
                    self.assertEqual(results[0]['status'], 'updated', results[0])
                    project, = changed
                    self.assertEqual([release['id'] for release in project['releases']],
                                     ['v1.0-p7728', f'v1.0-p{build}'])
                    release, artifact = importer.repository.recommended(project)
                    self.assertEqual(release['id'], f'v1.0-p{build}')
                    self.assertEqual(artifact['sha256'], digest)
                    self.assertEqual(artifact['product'], product)
                else:
                    self.assertEqual(results[0]['status'], 'rejected', results[0])
                    self.assertIn(reason, results[0]['reason'])
                    self.assertEqual(changed, [])
                    self.assertEqual(index, baseline)


class WorkflowTests(unittest.TestCase):
    def test_empty_patch_and_existing_update_pr_skip_push(self):
        workflow = (ROOT / '.github/workflows/refresh-publishers.yml').read_text()
        step = workflow.split('      - name: Open a review PR', 1)[1]
        script = dedent(step.split('        run: |\n', 1)[1].split('\n  report-publisher-failures:', 1)[0])
        with tempfile.TemporaryDirectory() as directory:
            patch_file = Path(directory) / 'publisher-updates.patch'
            shell = 'gh() { [[ "$1 $2" == "pr list" ]] || return 88; echo true; }; git() { return 89; }\n'
            for data, message in [('', ''), ('patch', 'An update PR is already open')]:
                patch_file.write_text(data)
                result = subprocess.run(['bash', '-ec', shell + script], cwd=directory,
                                        capture_output=True, text=True, check=True)
                if message:
                    self.assertIn(message, result.stdout)
                else:
                    self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
