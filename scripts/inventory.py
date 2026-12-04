"""Build the migration ledger from unfiltered upstream snapshots."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from aggregate_third_party import (AROUM, COLLECTION, HUB, Fetcher, GITHUB_URL,
                                   aroum_firmware_lines, atomic_write)

ROOT = Path(__file__).resolve().parents[1]


def inventory(collection, hub, readme, projects):
    reviewed = {(a['product'], a['sha256']) for p in projects for r in p['releases']
                for a in r['artifacts'] if a['available']
                and not any(w['sha256'] == a['sha256'] for w in p.get('withdrawals', []))}
    rows = []

    def add(source, section, key, data, status='needs-review'):
        if isinstance(data, dict) and (data.get('product'), data.get('sha256')) in reviewed:
            status = 'reviewed-artifact'
        rows.append(dict(source=source, section=section, key=key, status=status, evidence=data))

    for source, snapshot in [('2bbb', collection), ('hub', hub)]:
        if not snapshot.get('firmwares'):
            raise ValueError(f'{source}: empty firmware list')
        for row in snapshot['firmwares']:
            add(source, 'firmwares', row['id'], row)
    for section in ('excluded', 'missing', 'tools_by_description'):
        for repo in collection.get(section, []):
            add('2bbb', section, repo, repo, 'upstream-' + section)
    if hub.get('stock'):
        add('hub', 'stock', 'stock', hub['stock'])
    for row in hub.get('reserved', []):
        add('hub', 'reserved', row['ident'], row, 'reserved')
    for section in ('versions', 'fmhub', 'stars', 'talk'):
        for key, value in hub.get('smk37', {}).get(section, {}).items():
            add('hub', 'smk37.' + section, key, value)
    count = 0
    for line in aroum_firmware_lines(readme):
        if re.match(r'^\|\s*\d+\s*\|', line):
            info = re.split(r'(?<!\\)\|', line)[2]
            key = hashlib.sha256(info.encode()).hexdigest()
            add('aroum', 'custom', key, {'row': line, 'repos': sorted(set(GITHUB_URL.findall(info)))})
            count += 1
    if not count:
        raise ValueError('aroum: empty firmware table')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-dir', type=Path, default=Path('.cache/fm1-catalog'))
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('third-party/inventory.jsonl'))
    args = parser.parse_args()
    fetch = Fetcher(args.cache_dir, args.offline)
    hub = json.loads(fetch.get(HUB)['text'])
    rows = inventory(json.loads(fetch.get(COLLECTION)['text']), hub, fetch.get(AROUM)['text'],
                     [json.loads(p.read_bytes()) for p in sorted((ROOT / 'projects').glob('*.json'))])
    comparison = 'porownanie-firmware-hub.csv'
    with (ROOT / comparison).open(encoding='utf-8-sig', newline='') as stream:
        for record in csv.DictReader(stream):
            rows.append(dict(source='comparison', section='candidates', key=record['repo'],
                             status='needs-review', evidence=record))
    metadata = {'format': 1, 'sources': {'aroum': AROUM, 'hub': HUB, '2bbb': COLLECTION, 'comparison': comparison},
                'hub_license': hub['license'], 'hub_updated': hub['updated'],
                'counts': dict(Counter(r['source'] for r in rows))}
    atomic_write(args.output, ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n'
                                      for row in [metadata, *rows]))
    print(metadata['counts'])


if __name__ == '__main__':
    main()
