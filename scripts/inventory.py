"""Build the migration ledger from unfiltered upstream snapshots."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urljoin

from aggregate_third_party import (AROUM, COLLECTION, HUB, HUB_BASE, Fetcher, GITHUB_URL,
                                   aroum_firmware_lines, atomic_write, plain_text, repo_name)

ROOT = Path(__file__).resolve().parents[1]
COMPARISON = 'porownanie-firmware-hub.csv'
PACKAGE = re.compile(r'https?://[^\s)<>,;]+\.fwsc(?:\?[^\s)<>,;]*)?', re.I)
PRODUCT = re.compile(r'(?:FM-1|SMK-37 (?:Pro|Elite)|MKE-P37)_[0-9]+', re.I)
AUXILIARY = {'reserved', 'smk37.stars', 'smk37.talk', 'smk37.starsDay', 'creators', 'devices'}
EXCLUSIONS = {
    'tools_by_description': ('tool', '2bbb classified this repository as a tool'),
    'missing': ('needs-review', '2bbb reports a missing repository'),
    'excluded': ('excluded', '2bbb excluded this repository without a per-record reason'),
}


def repository_signals(values):
    result = set()
    for value in values:
        try:
            result.add(repo_name(value))
        except ValueError:
            continue
    return sorted(result)


def qualify(row, reviewed, publishers, candidates):
    source, section, data = row['source'], row['section'], row['evidence']
    if section in AUXILIARY:
        row.update(status='metadata', reason='Source reference data')
        return
    if section in EXCLUSIONS:
        row['status'], row['reason'] = EXCLUSIONS[section]
        row['signals'] = {'repositories': repository_signals([data])}
        return

    name = data.get('name') or (row['key'] if source == 'hub' else None)
    row['signals'] = {
        'name': ' '.join(name.casefold().split()) if name else None,
        'repositories': repository_signals([data.get('repo'), *data.get('repos', [])]),
        'head': data.get('head'),
    }
    row['reviewCandidates'] = sorted({
        project for key, values in row['signals'].items()
        for value in (values if isinstance(values, list) else [values]) if value
        for project in candidates.get((key, value), [])
    })
    packages = []
    if data.get('pkg'):
        packages.append({**data, 'url': urljoin(HUB_BASE, data['pkg']) if source == 'hub' else data['pkg']})
    packages.extend(data.get('upstream_releases') or [])
    packages.extend({'url': url} for url in PACKAGE.findall(' '.join(str(data.get(key) or '') for key in
                    ('row', 'wydania_zalaczniki', 'pliki_fwsc_w_repo'))))
    for item in data.get('tree_fwsc') or []:
        if isinstance(item, dict):
            packages.append(item)
        else:
            packages.append({'path': item})
    devices = data.get('devices') or (['FM-1'] if section == 'stock' else [None])
    row['variants'] = []
    for package in packages or [{}]:
        product, digest, size = (package.get(key) for key in ('product', 'sha256', 'size'))
        matches = reviewed.get((product, digest), [])
        reason = 'Product, SHA-256 and size match a reviewed artifact'
        if not (product or digest) and size and package.get('url'):
            matches = publishers.get((package['url'], size), [])
            reason = 'Exact publisher release URL and size match a reviewed artifact'
        if len(matches) == 1 and not product:
            product = matches[0]['product']
        for device in devices:
            variant = {'device': device, 'product': product,
                       'asset': {key: package[key] for key in ('url', 'path', 'name', 'tag', 'size', 'sha256')
                                 if key in package}}
            if (len(matches) == 1 and size == matches[0]['size']
                    and (device is None or device in (matches[0]['device'], matches[0]['deviceId']))):
                variant.update(status='reviewed-artifact', reason=reason, mapping=matches[0])
            elif not package:
                variant.update(status='no-package', reason='Source record contains no explicit FWSC package')
            elif not product or not PRODUCT.fullmatch(product):
                variant.update(status='unknown-model', reason='Exact encoded product requires package inspection')
            else:
                variant.update(status='needs-review', reason='Publisher provenance and package bytes require verification')
            if variant not in row['variants']:
                row['variants'].append(variant)
    statuses = {variant['status'] for variant in row['variants']}
    row['status'] = statuses.pop() if len(statuses) == 1 else 'mixed'
    row['reason'] = 'See individual variant decisions'


def inventory(collection, hub, readme, projects, comparison=()):
    reviewed = defaultdict(list)
    publishers = defaultdict(list)
    candidates = defaultdict(set)
    for project in projects:
        candidates['name', project['name'].casefold()].add(project['id'])
        withdrawn = {entry['sha256'] for entry in project.get('withdrawals', [])}
        for release in project['releases']:
            for artifact in release['artifacts']:
                upstream = artifact['upstream']
                for repo in repository_signals([upstream.get('repository'), project['links'].get('site')]):
                    candidates['repositories', repo].add(project['id'])
                if upstream.get('commit'):
                    candidates['head', upstream['commit']].add(project['id'])
                if artifact['available'] and artifact['sha256'] not in withdrawn:
                    device = artifact['product'].split('_', 1)[0]
                    mapping = {
                        'application': project['id'], 'release': release['id'], 'artifact': artifact['id'],
                        'size': artifact['size'], 'url': artifact['url'], 'sha256': artifact['sha256'],
                        'device': device, 'deviceId': 'm-vave-' + device.lower().replace(' ', '-'),
                        'evidence': artifact['evidence'], 'product': artifact['product'],
                    }
                    reviewed[artifact['product'], artifact['sha256']].append(mapping)
                    if upstream['type'] == 'github-release':
                        publishers[artifact['url'], artifact['size']].append(mapping)
    rows = []
    occurrences = Counter()

    def add(source, section, key, data):
        identity = (source, section, key)
        occurrences[identity] += 1
        record_id = json.dumps([*identity, occurrences[identity]], separators=(',', ':'), ensure_ascii=False)
        row = dict(source=source, section=section, key=key, recordId=record_id, present=True, evidence=data)
        qualify(row, reviewed, publishers, candidates)
        rows.append(row)

    for source, snapshot in [('2bbb', collection), ('hub', hub)]:
        if not snapshot.get('firmwares'):
            raise ValueError(f'{source}: empty firmware list')
        for row in snapshot['firmwares']:
            add(source, 'firmwares', row['id'], row)
    for section in EXCLUSIONS:
        for repo in collection.get(section, []):
            add('2bbb', section, repo, repo)
    if hub.get('stock'):
        add('hub', 'stock', 'stock', hub['stock'])
    for row in hub.get('reserved', []):
        add('hub', 'reserved', row['ident'], row)
    for section, entries in hub.get('smk37', {}).items():
        if isinstance(entries, dict):
            for key, value in entries.items():
                add('hub', 'smk37.' + section, key, value)
        else:
            add('hub', 'smk37.' + section, section, entries)
    for section in ('creators', 'devices'):
        for key, value in hub.get(section, {}).items():
            add('hub', section, key, value)
    count = 0
    for line in aroum_firmware_lines(readme):
        if re.match(r'^\|\s*\d+\s*\|', line):
            info = re.split(r'(?<!\\)\|', line)[2]
            key = hashlib.sha256(info.encode()).hexdigest()
            title = re.search(r'\*\*(.*?)\*\*', info)
            name = plain_text(title[1] if title else info.split('<br>')[0]).partition(' by ')[0]
            add('aroum', 'custom', key, {'row': line, 'name': name, 'repos': sorted(set(GITHUB_URL.findall(info)))})
            count += 1
    if not count:
        raise ValueError('aroum: empty firmware table')
    for record in comparison:
        add('comparison', 'candidates', record['repo'], record)
    return rows


def decision(row):
    return {key: row[key] for key in ('present', 'status', 'reason', 'variants') if key in row}


def reconcile(current, previous):
    old = {row['recordId']: row for row in previous if 'recordId' in row}
    changes = {'added': [], 'removed': [], 'changed': []}
    result = []
    for source_row in current:
        row = dict(source_row)
        key = row['recordId']
        prior = old.pop(key, None)
        if prior is None:
            changes['added'].append(key)
        else:
            history = prior.get('history', []).copy()
            if decision(prior) != decision(row):
                history.append(decision(prior))
            if history:
                row['history'] = history
            if row != prior:
                changes['changed'].append(key)
        result.append(row)
    for key, prior in old.items():
        if prior['present']:
            changes['removed'].append(key)
        result.append({**prior, 'present': False})
    return sorted(result, key=lambda row: row['recordId']), changes


def summarize(rows):
    present = [row for row in rows if row['present']]
    variants = [variant for row in present for variant in row.get('variants', [])]
    mapped = [v for v in variants if 'mapping' in v]
    applications = {v['mapping']['application'] for v in mapped}
    by_source = {}
    qualifications = {}
    for row in present:
        by_source.setdefault(row['source'], Counter())[row['section']] += 1
        qualifications.setdefault(row['source'], Counter()).update(
            v['status'] for v in row.get('variants', []))
    return {
        'counts': dict(Counter(row['source'] for row in present)),
        'sections': by_source,
        'recordStatuses': dict(Counter(row['status'] for row in present)),
        'applications': sorted(applications),
        'applicationCount': len(applications),
        'variantStatusesBySource': qualifications,
        'variantStatuses': dict(Counter(v['status'] for v in variants)),
        'unassignedVariants': len(variants) - len(mapped),
        'unassignedRecords': sum(any('mapping' not in v for v in row.get('variants', []))
                                 or row['status'] == 'needs-review' for row in present),
        'removedRecords': len(rows) - len(present),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-dir', type=Path, default=Path('.cache/fm1-catalog'))
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('third-party/inventory.jsonl'))
    args = parser.parse_args()
    fetch = Fetcher(args.cache_dir, args.offline)
    snapshots = {name: fetch.get(url)['text'] for name, url in [('hub', HUB), ('2bbb', COLLECTION), ('aroum', AROUM)]}
    hub = json.loads(snapshots['hub'])
    with (ROOT / COMPARISON).open(encoding='utf-8-sig', newline='') as stream:
        comparison = list(csv.DictReader(stream))
    rows = inventory(json.loads(snapshots['2bbb']), hub, snapshots['aroum'],
                     [json.loads(p.read_bytes()) for p in sorted((ROOT / 'projects').glob('*.json'))], comparison)
    previous = []
    if args.output.exists():
        previous = [json.loads(line) for line in args.output.read_text(encoding='utf-8').splitlines()][1:]
    rows, changes = reconcile(rows, previous)
    metadata = {'format': 2, 'sources': {'aroum': AROUM, 'hub': HUB, '2bbb': COLLECTION, 'comparison': COMPARISON},
                'inputSha256': {**{name: hashlib.sha256(raw.encode()).hexdigest() for name, raw in snapshots.items()},
                                'comparison': hashlib.sha256((ROOT / COMPARISON).read_bytes()).hexdigest()},
                'hub_license': hub['license'], 'hub_updated': hub['updated'], **summarize(rows)}
    atomic_write(args.output, ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n'
                                      for row in [metadata, *rows]))
    print(json.dumps({**metadata, 'changes': {key: len(ids) for key, ids in changes.items()}}, ensure_ascii=False))


if __name__ == '__main__':
    main()
