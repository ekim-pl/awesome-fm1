import base64
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

from jsonschema import ValidationError

import import_publishers
import repository
import sign_repository


OBSERVED = '2026-11-18T00:00:00Z'


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.index = repository.build_index()

    def project(self, name):
        return next(row for row in self.index['projects'] if row['id'] == name)

    def test_browser_installer_exports_without_package_metadata(self):
        project = self.project('teachie-beachie')
        component = repository.legacy_component(project)
        repository.catalog.validate(component)
        row, = component['firmwares']
        self.assertEqual(row['install'], project['links']['install'])
        self.assertEqual(row['version'], project['extensions']['browserInstaller']['version'])
        self.assertTrue(row['beta'])
        self.assertIsNone(row['pkg'])
        self.assertNotIn('sha256', row)
        self.assertNotIn('product', row)
        with self.assertRaises(ValidationError):
            repository.catalog.validate({**component, 'firmwares': [{**row, 'pkg': row['install']}]})

    def test_danzai_refresh_selects_latest_official_installer(self):
        project_id = 'danzai-sampla'
        config = {project_id: {'type': 'danzai-installer'}}
        project = self.project(project_id)
        project.pop('extensions', None)
        site = project['links']['site']
        html = b"""
            <a href="SAMPLA-1.10-Installer.html">Install</a>
            <a href="SAMPLA-1.9-Installer.html">Older installer</a>
            <a href="./SAMPLA-1.10-Installer.html#install">Same installer</a>
            <a href="https://example.com/firmware/sampla/SAMPLA-99.0-Installer.html">Mirror</a>
        """
        raw = bytes(960)
        metadata = {'version': '1.10', 'product': 'FM-1_987', 'sha256': hashlib.sha256(raw).hexdigest()}
        installer = ('const meta = ' + json.dumps(metadata) + '; const FW_B64 = "' +
                     base64.b64encode(raw).decode() + '";').encode()
        with patch.object(import_publishers, 'fetch_publisher_page', side_effect=[html, b'<html>', installer]), patch('time.sleep'), \
                patch.object(import_publishers.shrub, 'inspect', return_value='FM-1_987'):
            changed, results = import_publishers.prepare(self.index, config, {project_id}, OBSERVED)
        project, = changed
        self.assertEqual(project['links']['install'], site + 'SAMPLA-1.10-Installer.html')
        self.assertEqual(results[0]['status'], 'updated')
        self.assertIsNone(project['recommended'])
        row, = repository.legacy_component(project)['firmwares']
        self.assertEqual(row['sha256'], metadata['sha256'])
        self.assertEqual(row['version'], '1.10')
        self.assertIsNone(row['pkg'])

    def test_danzai_retries_missing_metadata_but_rejects_invalid_firmware(self):
        project = self.project('danzai-steppa')
        page = b'<a href="install/">Install</a>'
        partial = b'<script id="fw-data">YQ==</script>'
        invalid = partial + b'const meta = {"version":"1.0.1","product":"FM-1_1"}'
        with patch.object(import_publishers, 'fetch_publisher_page',
                          side_effect=[page, partial, invalid]) as fetch, patch('time.sleep'):
            with self.assertRaisesRegex(ValueError, 'Installer product differs'):
                with patch.object(import_publishers.shrub, 'inspect', return_value='FM-1_2'):
                    import_publishers.import_danzai_installer(project, OBSERVED, [])
            self.assertTrue(fetch.call_args.kwargs['revalidate'])
        new_installer = b'<a href="STEPPA-9.0-Installer.html">Install</a>'
        with patch.object(import_publishers, 'fetch_publisher_page',
                          side_effect=[new_installer, partial, partial, partial]), patch('time.sleep'):
            with self.assertRaisesRegex(ValueError, 'Missing installer metadata'):
                import_publishers.import_danzai_installer(project, OBSERVED, [])

    def test_danzai_defers_incomplete_response_for_reviewed_installer(self):
        project_id = 'danzai-steppa'
        original = deepcopy(self.project(project_id))
        config = {project_id: {'type': 'danzai-installer'}}
        link = original['links']['install']
        page = f'<a href="{link}">Install</a>'.encode()
        for reviewed, status in [(True, 'deferred'), (False, 'rejected')]:
            with self.subTest(reviewed=reviewed):
                project = self.project(project_id)
                if not reviewed:
                    del project['extensions']['embeddedFirmware']
                before = deepcopy(project)
                with patch.object(import_publishers, 'fetch_publisher_page',
                                  side_effect=[page] + [b'<html>Incomplete installer</html>'] * 3), \
                        patch('time.sleep'):
                    changed, (result,) = import_publishers.prepare(self.index, config, {project_id}, OBSERVED)
                self.assertEqual(changed, [])
                self.assertEqual(self.project(project_id), before)
                self.assertEqual(result['status'], status)
                self.assertIn('Missing installer metadata', result['reason'])
                if reviewed:
                    self.assertEqual(result['previousInstaller'], link)
                    self.assertEqual(result['previousVersion'], original['extensions']['embeddedFirmware']['version'])

    def test_danzai_extracts_custom_firmware_from_each_installer_format(self):
        raw = b'custom test firmware'
        encoded = base64.b64encode(raw).decode()
        digest = hashlib.sha256(raw).hexdigest()
        for name in ('intrepid', 'sampla', 'steppa', 'super16'):
            with self.subTest(name=name):
                meta = {'product': 'FM-1_987', 'version': '1.6', 'sha256': digest}
                if name == 'intrepid':
                    meta['pkg'] = 'data:application/octet-stream;base64,' + encoded
                payload = (f'const FW_B64 = "{encoded}";' if name == 'sampla' else
                           f'<script id="fw-data">{encoded}</script>')
                html = '<script id="v15-data">c3RvY2s=</script>' + payload + 'const meta = ' + json.dumps(meta)
                with patch.object(import_publishers.shrub, 'inspect', return_value=meta['product']):
                    info, decoded = import_publishers.inspect_installer(html, 'danzai-' + name)
                    self.assertEqual(decoded, raw)
                    self.assertEqual(info['sha256'], digest)
                    with self.assertRaisesRegex(ValueError, 'SHA-256'):
                        import_publishers.inspect_installer(html.replace(digest, '0' * 64), 'danzai-' + name)

    def test_danzai_elite_reads_base_package_and_checks_device(self):
        html = ('const META = { product: "SMK-37 Elite_970", version: "2.0.3", '
                'pkg: "YmFzZQ==", crew: [[0,147]], data: "YmFuaw==" };')
        with patch.object(import_publishers.shrub, 'inspect', return_value='SMK-37 Elite_970'):
            info, raw = import_publishers.inspect_installer(html, 'danzai-bangbang-smk37')
            self.assertEqual(raw, b'base')
            self.assertEqual(info['version'], '2.0.3')
        with patch.object(import_publishers.shrub, 'inspect', return_value='FM-1_970'):
            with self.assertRaisesRegex(ValueError, 'product'):
                import_publishers.inspect_installer(html.replace('SMK-37 Elite', 'FM-1'), 'danzai-kirakira-smk37')

    def test_danzai_changed_bytes_under_reviewed_version_preserve_previous_entry(self):
        project_id = 'danzai-steppa'
        original = deepcopy(self.project(project_id))
        previous = original['extensions']['embeddedFirmware']
        page = b'<a href="install/">Install</a>'
        altered = {**previous, 'sha256': '0' * 64}
        with patch.object(import_publishers, 'fetch_publisher_page', side_effect=[page, b'installer']), \
                patch.object(import_publishers, 'inspect_installer', return_value=(altered, b'')):
            changed, results = import_publishers.prepare(
                self.index, {project_id: {'type': 'danzai-installer'}}, {project_id}, OBSERVED)
        self.assertEqual(changed, [])
        self.assertEqual(results[0]['status'], 'rejected')
        self.assertEqual(self.project(project_id), original)

    def test_danzai_missing_official_installer_keeps_reviewed_link(self):
        project_id = 'danzai-intrepid'
        original = deepcopy(self.project(project_id))
        config = {project_id: {'type': 'danzai-installer'}}
        html = b'<a href="https://example.com/firmware/intrepid/INTREPID-99.0-Installer.html">Install</a>'
        fallback = {**original['extensions']['embeddedFirmware'], 'sha256': '0' * 64}
        with patch.object(import_publishers, 'fetch_publisher_page', side_effect=[html, b'installer']), \
                patch.object(import_publishers, 'inspect_installer', return_value=(fallback, b'')):
            changed, results = import_publishers.prepare(self.index, config, {project_id}, OBSERVED)
        self.assertEqual(changed, [])
        self.assertEqual(results[0]['status'], 'rejected')
        self.assertEqual(self.project(project_id), original)

    def test_danzai_refresh_checks_recorded_installer_when_landing_page_has_no_link(self):
        project_id = 'danzai-fm-ai'
        project = self.project(project_id)
        metadata = project['extensions']['embeddedFirmware']
        config = {project_id: {'type': 'danzai-installer'}}
        for observed, status in [(metadata, 'current'), ({**metadata, 'version': '2.0'}, 'rejected')]:
            with self.subTest(status=status), patch.object(
                import_publishers, 'fetch_publisher_page', side_effect=[b'<html></html>', b'installer'],
            ) as fetch, patch.object(import_publishers, 'inspect_installer', return_value=(observed, b'')):
                changed, results = import_publishers.prepare(self.index, config, {project_id}, OBSERVED)
                self.assertEqual(changed, [])
                self.assertEqual(results[0]['status'], status, results[0])
                self.assertEqual(fetch.call_args.args[0], project['links']['install'])

    def test_github_token_stays_on_metadata_requests(self):
        requests = []

        def opener(redirects):
            class Opener:
                def open(self, request, timeout):
                    requests.append(request)
                    if request.host == 'api.github.com':
                        requests.append(redirects.redirect_request(
                            request, None, 302, 'Found', {}, request.full_url + '?next=1'))
                    return BytesIO(b'ok')
            return Opener()

        with patch.dict('os.environ', GH_TOKEN='test-token'), patch.object(
                import_publishers, 'build_opener', side_effect=opener):
            import_publishers.github_fetch('https://api.github.com/repos/a/b/releases',
                                           {'api.github.com'}, 64, 'application/vnd.github+json')
            import_publishers.github_fetch('https://github.com/a/b/releases/download/v1/fw.fwsc',
                                           import_publishers.ASSET_HOSTS, 64, 'application/octet-stream')
        self.assertEqual(requests[0].get_header('Authorization'), 'Bearer test-token')
        self.assertIsNone(requests[1].get_header('Authorization'))
        self.assertIsNone(requests[2].get_header('Authorization'))

    def test_migration_preserves_legacy_install_entries(self):
        repository.export_legacy(self.index, check=True)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('config/repository.json', 'official/mvave-open.json', 'tfh/catalog.json', 'mutant/catalog.json'):
                path = root / name
                path.parent.mkdir()
                path.write_bytes((repository.ROOT / name).read_bytes())
            if (repository.ROOT / 'imports').is_dir():
                (root / 'imports').symlink_to(repository.ROOT / 'imports', target_is_directory=True)
            (root / 'projects').symlink_to(repository.ROOT / 'projects', target_is_directory=True)
            repository.export_legacy(repository.build_index(root), root=root)
            for name in ('catalog.json', 'catalogs/choralroot.json', 'catalogs/shrub.json', 'catalogs/sloop.json'):
                self.assertEqual(repository.read(root / name), repository.read(repository.ROOT / name))

    def test_legacy_github_row_uses_pinned_asset_resolution(self):
        for project_id in ('choralroot', 'sloop', 'snoop37-pro', 'snoop37-elite'):
            project = self.project(project_id)
            _, artifact = repository.recommended(project)
            row, = repository.legacy_component(project)['firmwares']
            self.assertIsNone(row['pkg'])
            self.assertEqual(row['asset'], artifact['upstream']['assetId'])
        shrub, = repository.legacy_component(self.project('shrub'))['firmwares']
        self.assertEqual(shrub['pkg'], repository.recommended(self.project('shrub'))[1]['url'])

    def test_flm_downloads_use_model_specific_release_urls(self):
        for project_id in ('jpt-8-smk37-pro', 'jpt-8-smk37-elite', 'jr-106-smk37-pro'):
            project = self.project(project_id)
            _, artifact = repository.recommended(project)
            row, = repository.legacy_component(project)['firmwares']
            self.assertEqual(row['pkg'], artifact['url'])
            self.assertEqual(row['asset'], artifact['upstream']['assetId'])
            self.assertNotIn('install', row)

    def test_combined_catalog_includes_both_model_specific_smk_entries(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            repository.export_legacy(self.index, root=root)
            combined = repository.read(root / 'catalog.json')
        for model in ('Pro', 'Elite'):
            project = self.project('snoop37-' + model.lower())
            row, = repository.legacy_component(project)['firmwares']
            self.assertEqual(row['product'].split('_')[0], 'SMK-37 ' + model)
            self.assertIn(row, combined['firmwares'])

    def test_withdrawal_requires_explicit_recommendation_change(self):
        shrub = self.project('shrub')
        _, artifact = repository.recommended(shrub)
        shrub['withdrawals'] = [{'sha256': artifact['sha256'], 'reason': 'Example', 'withdrawnAt': OBSERVED}]
        with self.assertRaisesRegex(ValueError, 'withdrawn'):
            repository.validate(self.index)
        shrub['recommended'] = None
        repository.validate(self.index)
        self.assertEqual(repository.legacy_component(shrub)['firmwares'], [])

    def test_wrong_github_url_cannot_masquerade_as_release_asset(self):
        _, artifact = repository.recommended(self.project('sloop'))
        artifact['url'] = artifact['url'].replace('v2.8.5/', 'other-tag/')
        with self.assertRaisesRegex(ValueError, 'Unexpected release asset URL'):
            repository.validate(self.index)

    def test_shrub_reused_url_keeps_history_and_resets_compatibility(self):
        project = self.project('shrub')
        _, old = repository.recommended(project)
        old['legacyChip'] = 'new'
        with patch.object(import_publishers.shrub, 'observe', return_value=(
            {'firmware': '1.08', 'commit': 'new', 'dirty': True}, old['url'], b'1' * 960,
        )), patch.object(import_publishers.shrub, 'inspect', return_value=old['product']):
            import_publishers.import_shrub(project, OBSERVED, [])
        release, current = repository.recommended(project)
        self.assertFalse(old['available'])
        self.assertEqual(old['legacyChip'], 'new')
        self.assertEqual(current['legacyChip'], 'unknown')
        self.assertEqual(release['version'], '1.08')
        self.assertIs(current['upstream']['dirty'], True)
        repository.validate(self.index)

    def test_shrub_editor_commit_can_change_with_identical_package(self):
        project = self.project('shrub')
        release, current = repository.recommended(project)
        raw = b'x' * 960
        current.update(size=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        before = deepcopy(project)
        metadata = {'firmware': release['version'], 'commit': 'changed', 'dirty': False}
        with patch.object(import_publishers.shrub, 'observe', return_value=(metadata, current['url'], raw)), \
                patch.object(import_publishers.shrub, 'inspect', return_value=current['product']):
            import_publishers.import_shrub(project, OBSERVED, [])
        self.assertEqual(project, before)

    def github_fixture(self):
        project = self.project('choralroot')
        _, current = repository.recommended(project)
        config = repository.read(repository.ROOT / 'config/publishers.json')['choralroot']
        repo = config['repository']
        package = b'a' * 960

        def release(tag, day, beta=False, url=None, sha256=None, size=960, asset_id=1234):
            name = config['assetTemplate'].format(version=tag[1:])
            return {
                'tag_name': tag, 'published_at': f'2026-11-{day}T00:00:00Z', 'draft': False,
                'prerelease': beta,
                'assets': [{'name': name, 'state': 'uploaded', 'id': asset_id, 'size': size,
                            'digest': f"sha256:{sha256 or hashlib.sha256(package).hexdigest()}",
                            'browser_download_url': url or f'https://github.com/{repo}/releases/download/{tag}/{name}'}],
            }

        anchor = release(current['upstream']['tag'], '12', url=current['url'], sha256=current['sha256'],
                         size=current['size'], asset_id=int(current['upstream']['assetId']))
        return project, config, current, package, release, anchor

    def test_choralroot_keeps_stable_and_excludes_smk37(self):
        project, config, current, package, release, anchor = self.github_fixture()
        original_ids = [row['id'] for row in project['releases']]
        previous_recommendation = project['recommended']['release']
        beta = release('v9.99-rc1', '14', beta=True)
        smk37 = release('v9.99-smk37.1', '15')
        with patch.object(import_publishers, 'github_fetch', side_effect=[
            json.dumps([smk37, beta, anchor]).encode(), package, json.dumps(beta["assets"][0]).encode(),
        ]) as fetch, patch.object(import_publishers.shrub, 'inspect', return_value=current['product']):
            import_publishers.import_github(project, config, OBSERVED, [])
        self.assertEqual(fetch.call_count, 3)
        self.assertEqual([row['id'] for row in project['releases']], original_ids + ['v9.99-rc1'])
        self.assertEqual(project['recommended']['release'], previous_recommendation)
        repository.validate(self.index)

    def test_github_replaced_reviewed_bytes_fail(self):
        project, config, current, package, _, anchor = self.github_fixture()
        original = deepcopy(project)
        anchor['assets'][0].update(size=len(package), digest=f"sha256:{hashlib.sha256(package).hexdigest()}")
        with patch.object(import_publishers, 'github_fetch', side_effect=[
            json.dumps([anchor]).encode(), package, json.dumps(anchor["assets"][0]).encode(),
        ]), patch.object(import_publishers.shrub, 'inspect', return_value=current['product']):
            with self.assertRaisesRegex(ValueError, 'Reviewed release asset changed'):
                import_publishers.import_github(project, config, OBSERVED, [])
        self.assertEqual(project, original)

    def test_github_product_transition_requires_the_reviewed_digest(self):
        project, config, _, package, release, anchor = self.github_fixture()
        tag = 'v9.99'
        candidate = release(tag, '14')
        product = 'FM-1_999'
        digest = hashlib.sha256(package).hexdigest()
        for approved in ['0' * 64, digest]:
            with self.subTest(approved=approved), patch.object(import_publishers, 'github_fetch', side_effect=[
                json.dumps([candidate, anchor]).encode(), package, json.dumps(candidate['assets'][0]).encode(),
            ]), patch.object(import_publishers.shrub, 'inspect', return_value=product):
                settings = {**config, 'productTransitions': {tag: {'product': product, 'sha256': approved}}}
                if approved != digest:
                    with self.assertRaisesRegex(ValueError, 'SHA-256 differs from the verified product transition'):
                        import_publishers.import_github(project, settings, OBSERVED, [])
                else:
                    import_publishers.import_github(project, settings, OBSERVED, [])
                    self.assertEqual(repository.recommended(project)[1]['product'], product)


    def test_clatter_filename_matches_digest_prefix(self):
        project = self.project('clatter-pocket')
        release, artifact = repository.recommended(project)
        config = repository.read(repository.ROOT / 'config/publishers.json')[project['id']]
        asset = {'name': artifact['url'].rsplit('/', 1)[1], 'id': int(artifact['upstream']['assetId']),
                 'state': 'uploaded', 'size': artifact['size'], 'digest': 'sha256:' + artifact['sha256'],
                 'browser_download_url': artifact['url']}
        listing = [{'tag_name': release['id'], 'published_at': release['publishedAt'], 'draft': False,
                    'prerelease': False, 'assets': [asset]}]
        with patch.object(import_publishers, 'github_fetch', return_value=json.dumps(listing).encode()):
            import_publishers.import_github(project, config, OBSERVED, [])
        asset['digest'] = 'sha256:' + '0' * 64
        with patch.object(import_publishers, 'github_fetch', return_value=json.dumps(listing).encode()):
            with self.assertRaisesRegex(ValueError, 'expected exactly one asset'):
                import_publishers.import_github(project, config, OBSERVED, [])

    def test_removed_reviewed_asset_fails(self):
        project, config, _, _, _, anchor = self.github_fixture()
        anchor['assets'].clear()
        with patch.object(import_publishers, 'github_fetch', return_value=json.dumps([anchor]).encode()):
            with self.assertRaisesRegex(ValueError, 'expected exactly one asset'):
                import_publishers.import_github(project, config, OBSERVED, [])

    def test_github_republished_during_download_fails(self):
        project, config, current, package, release, anchor = self.github_fixture()
        candidate = release('v9.99', '14')
        changed = dict(candidate['assets'][0], updated_at='2026-11-15T00:00:00Z')
        original = deepcopy(project)
        with patch.object(import_publishers, 'github_fetch', side_effect=[
            json.dumps([candidate, anchor]).encode(), package, json.dumps(changed).encode(),
        ]), patch.object(import_publishers.shrub, 'inspect', return_value=current['product']):
            with self.assertRaisesRegex(ValueError, 'changed during download'):
                import_publishers.import_github(project, config, OBSERVED, [])
        self.assertEqual(project, original)


class SigningTests(unittest.TestCase):
    def test_sign_and_reject_tamper_wrong_key_expiry_and_replay(self):
        now = datetime(2026, 11, 18, tzinfo=timezone.utc)
        index = repository.build_index()
        with TemporaryDirectory() as directory:
            private = Path(directory) / 'test.pem'
            sign_repository.openssl('genpkey', '-algorithm', 'Ed25519', '-out', str(private))
            public = sign_repository.openssl('pkey', '-in', str(private), '-pubout', '-outform', 'DER')
            pin = hashlib.sha256(public).hexdigest()
            signed = sign_repository.sign(index, private, pin, 100, now)

        self.assertEqual(sign_repository.verify(signed, pin, now)['index'], index)
        with self.assertRaisesRegex(ValueError, 'pinned fingerprint'):
            sign_repository.verify(signed, 'a' * 64, now)
        with self.assertRaisesRegex(ValueError, 'replayed'):
            sign_repository.verify(signed, pin, now, minimum_sequence=101)
        with self.assertRaisesRegex(ValueError, 'expired'):
            sign_repository.verify(signed, pin, now + timedelta(days=14))
        tampered = json.loads(signed)
        payload = base64.b64decode(tampered['payload']).replace(b'Awesome FM-1', b'Awesome FM-2')
        tampered['payload'] = base64.b64encode(payload).decode('ascii')
        with self.assertRaises(subprocess.CalledProcessError):
            sign_repository.verify(repository.encode(tampered), pin, now)


if __name__ == '__main__':
    unittest.main()
