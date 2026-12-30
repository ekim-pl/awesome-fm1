"""Build/check local catalogs. No publisher requests and no firmware downloads."""
import argparse
from datetime import date, datetime
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema/catalog.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA)
CHIP_SOURCES = {
    'mutant': 'https://mutant.cloud/',
    'tfh': 'The Firmware Hub – https://thefirmwarehub.com/ (CC BY 4.0)',
}


def chip_index(inputs):
    """Collect FM-1 observations before URL selection or deduplication."""
    index = {}
    for source in CHIP_SOURCES:
        for item in inputs.get(source, []):
            product, digest, size = item.get('product'), item.get('sha256'), item.get('size')
            chip = item.get('chip')
            if (item.get('active') is False or chip not in ('old', 'new', 'any')
                    or not isinstance(product, str) or not product.startswith('FM-1_')
                    or not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest)
                    or type(size) is not int):
                continue
            reports = index.setdefault((digest, product, size), {})
            reports[source] = chip if reports.get(source, chip) == chip else 'conflict'
    return index


def with_chip(row, index):
    """Recompute imported claims even for cached packages, preserving reviewed ratings."""
    if not row.get('product', '').startswith('FM-1_'):
        return row
    if not row.get('origin') and 'chipSources' not in row and row.get('chip') in ('old', 'new'):
        return row
    result = dict(row, chip='unknown')
    result.pop('chipSources', None)
    reports = index.get((row.get('sha256'), row['product'], row.get('size')))
    if reports:
        result['chipSources'] = reports
        # "any" means neither chip ID was detected. It cannot authorize a flash.
        values = set(reports.values())
        if values == {'new'} or values == {'old'}:
            result['chip'] = next(iter(values))
    return result


def validate(catalog):
    VALIDATOR.validate(catalog)
    ids = [entry["id"] for entry in catalog["firmwares"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate firmware ID within a catalog")


def combine(catalogs):
    entries = []
    dates = []
    for catalog in catalogs:
        validate(catalog)
        # This repository writes ISO UTC timestamps; the Android importer also accepts Hub dates.
        stamp = datetime.fromisoformat(catalog["updated"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("Component updated must include its timezone")
        dates.append((stamp, catalog["updated"]))
        entries.extend(catalog["firmwares"])
        if catalog.get("stock"):
            raise ValueError("Stock aggregation is not implemented; do not silently discard it")
    if not dates:
        raise ValueError("At least one component catalog is required")
    result = {"updated": max(dates)[1], "firmwares": sorted(entries, key=lambda item: item["id"])}
    validate(result)
    return result


def exclusions(projects):
    blocked = set()
    for project in projects:
        blocked.update(w['sha256'] for w in project.get('withdrawals', []))
        for release in project['releases']:
            blocked.update(a['sha256'] for a in release['artifacts'])
        embedded = project.get('extensions', {}).get('embeddedFirmware')
        if embedded:
            blocked.add(embedded['sha256'])
    return blocked


def publisher_only_repositories(root):
    path = root / 'config/publishers.json'
    if not path.is_file():
        return set()
    publishers = json.loads(path.read_bytes())
    return {entry['repository'].lower() for entry in publishers.values()
            if entry['type'] == 'github-release' and entry.get('excludeAutomaticImports')}


def newer(candidate, current):
    if candidate.get('version') and candidate.get('version') == current.get('version'):
        return False
    if candidate.get('beta') and not current.get('beta'):
        return False

    def version(row):
        match = re.fullmatch(r'[vV]?(\d{1,15}(?:\.\d{1,15}){0,5})', row.get('version', ''))
        if match:
            return tuple(int(i) for i in match[1].split('.'))

    left, right = version(candidate), version(current)
    if left and right:
        return left > right
    dates = [(row.get('published') or row.get('date') or '')[:10] for row in (candidate, current)]
    try:
        return datetime.strptime(dates[0], '%Y-%m-%d') > datetime.strptime(dates[1], '%Y-%m-%d')
    except ValueError:
        return False


def with_imports(root, combined, projects):
    path = root / 'imports/verified.json'
    if not path.is_file():
        return combined
    imported = json.loads(path.read_bytes())
    validate(imported)
    blocked = exclusions(projects)
    publisher_only = publisher_only_repositories(root)
    reviewed = combined['firmwares']
    blocked.update(r['sha256'] for r in reviewed if 'sha256' in r)
    rows = {r['id']: r for r in reviewed}

    # A product number alone never identifies the publisher or device variant.
    def key(row):
        return ((row.get('repo') or '').lower(), row['product'])

    matches = {}
    for row in reviewed:
        if row.get('repo'):
            matches.setdefault(key(row), []).append(row)
    offers = {}
    for row in imported['firmwares']:
        if row['sha256'] in blocked or (row.get('repo') or '').lower() in publisher_only:
            continue
        blocked.add(row['sha256'])
        offers.setdefault(key(row), []).append(row)
    for identity, variants in offers.items():
        targets = matches.get(identity, [])
        for row in variants:
            if len(targets) == len(variants) == 1:
                target = targets[0]
                prefix = f"https://github.com/{identity[0]}/releases/download/"
                if row['pkg'].lower().startswith(prefix) and newer(row, target):
                    rows[target['id']] = dict(row, id=target['id'], name=target['name'],
                                              author=target.get('author', ''))
                continue
            if row['id'] in rows:
                raise ValueError('Automatic ID conflicts with reviewed project')
            rows[row['id']] = row
    merged = combine([{'updated': combined['updated'], 'firmwares': list(rows.values())},
                      {'updated': imported['updated'], 'firmwares': []}])
    merged['sources'] = {**CHIP_SOURCES,
                         'third-party': 'https://github.com/ekim-pl/awesome-fm1/tree/main/third-party'}
    return merged


def flasher_catalog(root, combined, projects):
    # Released Flashers reject the entire feed if a row lacks package identity.
    # Browser-only installers belong in the site and their standalone catalogs.
    packages = [row for row in combined['firmwares'] if 'sha256' in row and 'product' in row]
    combined = with_imports(root, {**combined, 'firmwares': packages}, projects)

    path = root / 'official/mvave-open.json'
    if path.is_file():
        official = json.loads(path.read_bytes())
        validate(official)
        known_hashes = exclusions(projects)
        known_hashes.update(row['sha256'] for row in combined['firmwares'])
        official_packages = []
        for row in official['firmwares']:
            digest = row['sha256']
            if digest not in known_hashes:
                official_packages.append(dict(row, id=f"mvave-open-{row['id']}", origin='mvave-open'))
                known_hashes.add(digest)

        # The vendor snapshot records a UTC calendar day, without a time.
        stamp = date.fromisoformat(official['updated']).isoformat() + 'T00:00:00Z'
        merged = combine([combined, {**official, 'updated': stamp, 'firmwares': official_packages}])
        combined.update(merged)

    if len(json.dumps(combined, ensure_ascii=False, indent=2).encode()) + 1 > 4 * 1024 * 1024:
        raise ValueError('Main catalog exceeds the FM-1 Flasher limit of 4 MiB')
    return combined


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing catalog.json")
    args = parser.parse_args()
    paths = sorted((ROOT / "catalogs").glob("*.json"))
    combined = combine([json.loads(path.read_text()) for path in paths])
    projects = [json.loads(p.read_bytes()) for p in (ROOT / 'projects').glob('*.json')]
    combined = flasher_catalog(ROOT, combined, projects)
    target = ROOT / "catalog.json"
    if args.check:
        existing = json.loads(target.read_text())
        validate(existing)
        if existing != combined:
            raise ValueError("catalog.json differs from its components; run python3 scripts/catalog.py")
    else:
        target.write_text(json.dumps(combined, ensure_ascii=False, indent=2) + "\n")
    print(f"Validated {len(paths)} component catalog(s), {len(combined['firmwares'])} firmware(s)")


if __name__ == "__main__":
    main()
