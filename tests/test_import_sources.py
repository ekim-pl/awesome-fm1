import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1] / 'scripts'), *sys.path]):
    import catalog
    import import_sources as sources


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.raw = bytes(1024)
        self.row = dict(id='one', name='One', author='Alice', repo='alice/one', version='2.0',
                        product='FM-1_123', sha256=sources.sha256(self.raw).hexdigest(),
                        size=len(self.raw), pkg='https://github.com/alice/one/releases/download/v2/one.fwsc')
        self.original = sources.normalize('mutant', self.row)

    def test_duplicates_reuse_verification_and_withdrawals_take_precedence(self):
        inputs = {'mutant': [self.row], 'tfh': [dict(self.row, pkg='fw/one.fwsc')]}
        with patch.object(sources, 'fetch_publisher_page', return_value=self.raw) as fetch, \
                patch.object(sources.shrub, 'inspect', return_value='FM-1_123'):
            rows, counts = sources.refresh(inputs, [], set())
            self.assertEqual(rows, [self.original])
            self.assertEqual(counts['duplicate or excluded'], 1)
            self.assertEqual(sources.refresh(inputs, rows, set())[0], rows)
            self.assertEqual(sources.refresh(inputs, rows, {self.row['sha256']})[0], [])
            fetch.assert_called_once()

    def test_reject_invalid_package_or_mismatched_metadata(self):
        with patch.object(sources, 'fetch_publisher_page', return_value=self.raw):
            for changes in ({}, {'sha256': 'a' * 64}, {'size': 1050}):
                with self.assertRaises(ValueError):
                    sources.verify(dict(self.original, **changes))
            with patch.object(sources.shrub, 'inspect', return_value='SMK-37 Pro_123'):
                with self.assertRaises(ValueError):
                    sources.verify(self.original)

    def test_release_precedes_mirror_and_survives_refresh(self):
        mirror = dict(self.row, pkg='fw/one.fwsc')
        release = dict(self.row, pkg=self.row['pkg'].replace('/v2/', '/fm1/v2/'))
        inputs = {'tfh': [mirror], 'mutant': [release]}
        with patch.object(sources, 'verify', side_effect=lambda row: row) as verify:
            rows, _ = sources.refresh(inputs, [], set())
            self.assertEqual(rows, [sources.normalize('mutant', release)])
            verify.assert_called_once_with(rows[0])

            prior = sources.normalize('tfh', release)
            rows, _ = sources.refresh({'tfh': [mirror]}, [prior], set())
            self.assertEqual(rows, [prior])
            verify.assert_called_once()

            changed = dict(mirror, sha256='d' * 64, version='3.0')
            rows, _ = sources.refresh({'tfh': [changed]}, [prior], set())
            self.assertEqual(rows, [sources.normalize('tfh', changed)])

    def test_deduplicate_after_discovery_digest_is_known(self):
        mirror = dict(self.row, pkg='fw/one.fwsc')
        asset = dict(tag='v2', name='one.fwsc', url=self.row['pkg'], size=len(self.raw))
        record = dict(repo=self.row['repo'], upstream_releases=[asset])
        discovery = dict(name='One', catalog_meta={'collection': [record]})
        inputs = {'tfh': [mirror], 'third-party': [discovery]}
        with patch.object(sources, 'fetch_publisher_page', return_value=self.raw), \
                patch.object(sources.shrub, 'inspect', return_value=self.row['product']):
            rows, counts = sources.refresh(inputs, [], set())
            self.assertEqual([row['pkg'] for row in rows], [self.row['pkg']])
            self.assertEqual(counts['duplicate after inspection'], 1)

    def test_published_packages_have_unique_digests(self):
        for path in ('imports/verified.json', 'catalog.json'):
            rows = json.loads((sources.ROOT / path).read_bytes())['firmwares']
            self.assertEqual(len(rows), len({row['sha256'] for row in rows}), path)

    def test_thumbnail_updates_reuse_package_verification(self):
        card = 'https://mutant.cloud/shots/one.png?v=123'
        inputs = {'mutant': [dict(self.row, card=card)]}
        with patch.object(sources, 'verify') as verify:
            rows, _ = sources.refresh(inputs, [self.original], set())
            self.assertEqual(rows, [dict(self.original, card=card)])
            rows, _ = sources.refresh({'mutant': [self.row]}, rows, set())
            self.assertEqual(rows, [self.original])
            verify.assert_not_called()

    def test_chip_metadata_refreshes_independently_of_download_source(self):
        release = dict(self.row, chip='new')
        mirror = dict(self.row, pkg='fw/one.fwsc', chip='new')
        with patch.object(sources, 'verify') as verify:
            rows, _ = sources.refresh({'mutant': [release], 'tfh': [mirror]}, [self.original], set())
            self.assertEqual(rows, [dict(self.original, chip='new', chipSources={'mutant': 'new', 'tfh': 'new'})])
            rows, _ = sources.refresh({'mutant': [release], 'tfh': [dict(mirror, chip='old')]}, rows, set())
            self.assertEqual(rows, [dict(self.original, chipSources={'mutant': 'new', 'tfh': 'old'})])
            rows, _ = sources.refresh({'mutant': [self.row], 'tfh': [dict(mirror, chip='old')]}, rows, set())
            self.assertEqual(rows, [dict(self.original, chip='old', chipSources={'tfh': 'old'})])
            rows, _ = sources.refresh({'mutant': [self.row]}, rows, set())
            self.assertEqual(rows, [self.original])
            verify.assert_not_called()

    def test_chip_evidence_requires_the_exact_fm1_package(self):
        report = dict(self.row, chip='new')
        for change in (dict(size=1025), dict(product='FM-1_124'), dict(sha256='c' * 64),
                       dict(active=False), dict(chip='unrecognized')):
            index = catalog.chip_index({'mutant': [dict(report, **change)], 'third-party': [report]})
            self.assertEqual(catalog.with_chip(self.original, index), self.original)
        smk = dict(report, product='SMK-37 Pro_123')
        self.assertEqual(catalog.chip_index({'tfh': [smk]}), {})
        reviewed = dict(self.row, chip='old')
        self.assertEqual(catalog.with_chip(reviewed, catalog.chip_index({'tfh': [report]})), reviewed)

    def test_ambiguous_chip_evidence_does_not_authorize_installation(self):
        for ratings, expected in ((['any'], 'any'), (['new', 'old'], 'conflict'), (['old', 'new'], 'conflict')):
            index = catalog.chip_index({'tfh': [dict(self.row, chip=value) for value in ratings]})
            self.assertEqual(catalog.with_chip(self.original, index), dict(self.original, chipSources={'tfh': expected}))

    def test_failed_upgrade_never_inherits_chip_from_a_different_hash(self):
        previous = dict(self.original, chip='old', chipSources={'mutant': 'old'})
        changed = dict(self.row, sha256='d' * 64, chip='new', version='3.0')
        with patch.object(sources, 'verify', side_effect=OSError):
            rows, _ = sources.refresh({'mutant': [changed]}, [previous], set())
        self.assertEqual(rows, [self.original])

    def test_imported_chips_match_current_snapshots(self):
        inputs = {name: json.loads((sources.ROOT / name / 'catalog.json').read_bytes())['firmwares']
                  for name in catalog.CHIP_SOURCES}
        index = catalog.chip_index(inputs)
        for row in json.loads((sources.ROOT / 'imports/verified.json').read_bytes())['firmwares']:
            self.assertEqual(row, catalog.with_chip(row, index), row['id'])

    def test_download_scope(self):
        for url in ['https://localhost/a.fwsc', 'http://thefirmwarehub.com/fw/a.fwsc',
                    'https://github.com/bob/one/releases/download/v2/a.fwsc',
                    'https://thefirmwarehub.com/fw/../file.fwsc', 'https://thefirmwarehub.com/fw/%2Ffile.fwsc']:
            with self.assertRaises(ValueError):
                sources.origins(url, 'alice/one')
        self.assertEqual(sources.normalize('tfh', dict(self.row, pkg='fw/one.fwsc'))['pkg'],
                         'https://thefirmwarehub.com/fw/one.fwsc')

    def test_third_party_release_with_no_declared_identity(self):
        asset = dict(tag='v2', name='one-v2.fwsc', url=self.row['pkg'], size=len(self.raw),
                     published='2026-03-01T00:00:00Z')
        record = dict(repo='alice/one', upstream_releases=[asset, dict(asset, tag='v1', published='2025')])
        item = dict(name='One', author='Alice', catalog_meta={'collection': [record]})
        with patch.object(sources, 'fetch_publisher_page', return_value=self.raw), \
                patch.object(sources.shrub, 'inspect', return_value='FM-1_123'):
            rows, _ = sources.refresh({'third-party': [item]}, [], set())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['sha256'], self.row['sha256'])
        self.assertEqual(rows[0]['product'], self.row['product'])

    def test_failed_or_older_update_retains_prior_version(self):
        old = dict(self.original, version='3.0', sha256='d' * 64)
        with patch.object(sources, 'verify', side_effect=OSError):
            self.assertEqual(sources.refresh({'mutant': [self.row]}, [old], set())[0], [old])
        with patch.object(sources, 'verify', return_value=self.original):
            self.assertEqual(sources.refresh({'mutant': [self.row]}, [old], set())[0], [old])
            old['version'] = '1.0'
            self.assertEqual(sources.refresh({'mutant': [self.row]}, [old], set())[0], [self.original])

    def test_root_upgrades_preserving_id_and_separates_other_publishers(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'imports').mkdir()
            current = dict(self.row, version='1.0', sha256='a' * 64)
            base = dict(updated='2026-01-01T00:00:00Z', firmwares=[current])
            other = dict(self.original, id='another', repo='bob/two', sha256='c' * 64)
            def merge(candidate):
                (root / 'imports/verified.json').write_text(json.dumps(dict(base, firmwares=[candidate, other])))
                return {r['id']: r for r in catalog.with_imports(root, base, [])['firmwares']}
            rows = merge(self.original)
            self.assertEqual(set(rows), {'one', 'another'})
            self.assertEqual(rows['one']['version'], '2.0')
            self.assertEqual(merge(dict(self.original, beta=True))['one'], current)
            self.assertEqual(merge(dict(self.original, version='0.5'))['one'], current)

    def test_publisher_only_repository_cannot_return_through_automatic_imports(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'config').mkdir()
            (root / 'imports').mkdir()
            publishers = {'one': {'type': 'github-release', 'repository': 'Alice/One',
                                  'excludeAutomaticImports': True}}
            (root / 'config/publishers.json').write_text(json.dumps(publishers))
            publisher_only = catalog.publisher_only_repositories(root)
            with patch.object(sources, 'verify') as verify:
                rows, _ = sources.refresh({'mutant': [self.row]}, [self.original], set(),
                                          publisher_only=publisher_only)
                self.assertEqual(rows, [])
                verify.assert_not_called()

            current = dict(self.row, version='1.0', sha256='a' * 64)
            base = dict(updated='2026-01-01T00:00:00Z', firmwares=[current])
            (root / 'imports/verified.json').write_text(json.dumps(dict(base, firmwares=[self.original])))
            self.assertEqual(catalog.with_imports(root, base, [])['firmwares'], [current])

    def test_version_order_and_release_channels(self):
        self.assertTrue(catalog.newer(dict(version='v2.10'), dict(version='2.9')))
        self.assertFalse(catalog.newer(dict(version='1.0', date='2026-03-01'),
                                       dict(version='1.2', date='2026-02-01')))
        self.assertFalse(catalog.newer(dict(version='nightly', date='2026-03-01'),
                                       dict(version='nightly', date='2026-02-01')))
        self.assertTrue(catalog.newer(dict(version='v3-beta', beta=True, date='2026-03-01'),
                                      dict(version='v2-beta', beta=True, date='2026-02-01')))

    def test_historical_and_withdrawn_packages_cannot_reappear(self):
        project = dict(releases=[dict(artifacts=[dict(sha256='a' * 64)])],
                       withdrawals=[dict(sha256='b' * 64)],
                       extensions={'embeddedFirmware': dict(sha256='c' * 64)})
        self.assertEqual(catalog.exclusions([project]), {v * 64 for v in 'abc'})

    def test_package_crc_matches_standard_check_value(self):
        self.assertEqual(sources.shrub.crc(b'123456789'), 0x31c3)

    def test_unreachable_package_uses_verified_mirror(self):
        hub = dict(self.row, pkg='fw/one.fwsc')
        inputs = {'mutant': [self.row], 'tfh': [hub]}
        with patch.object(sources, 'fetch_publisher_page', side_effect=[OSError(), self.raw]), \
                patch.object(sources.shrub, 'inspect', return_value='FM-1_123'):
            rows, counts = sources.refresh(inputs, [], set())
        self.assertEqual(rows, [sources.normalize('tfh', hub)])
        self.assertEqual(counts['accepted via alternate source'], 1)
