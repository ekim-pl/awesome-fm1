#!/usr/bin/env python3
"""Refresh the M-VAVE OPEN catalog from the vendor's official workbenches."""

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from aggregate_third_party import Fetcher, atomic_write

ORIGIN = 'https://open.m-vave.com'
CACHE_DIR = Path('.cache/fm1-catalog')
ASSET_SCRIPT = re.compile(r'"((?:/|\./)assets/(?:fm1|smk37)/([0-9a-f]{64})\.js)"')
MANIFEST = re.compile(r'\bconst\s+FM1_PACKAGE\s*=\s*(?=\{)')


def fetch_page(fetch, url):
    response = fetch.get(url)
    if urlsplit(response['url']).netloc != 'open.m-vave.com' or not response['url'].startswith('https://'):
        raise ValueError(f'Unexpected M-VAVE response URL: {response["url"]}')
    return response['url'], response['text']


def workbench_manifest(fetch, url):
    site, page = fetch_page(fetch, url)
    for path, digest in dict.fromkeys(ASSET_SCRIPT.findall(page)):
        script_url, script = fetch_page(fetch, urljoin(site, path))
        if hashlib.sha256(script.encode()).hexdigest() != digest:
            raise ValueError(f'M-VAVE script hash mismatch: {script_url}')
        if match := MANIFEST.search(script):
            manifest, _ = json.JSONDecoder().raw_decode(script[match.end():])
            return site, manifest
    raise ValueError(f'No firmware manifest in {site}')


def firmware(entry_id, name, site, manifest, product_prefix, *, factory=False):
    product = manifest['product']
    version = manifest['release_version']
    digest = manifest['sha256']
    if not re.fullmatch(re.escape(product_prefix) + r'_\d+', product):
        raise ValueError(f'Unexpected product for {name}: {product}')
    if not re.fullmatch(r'V\d+', version) or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError(f'Invalid version or SHA-256 for {name}')
    package = urljoin(site, manifest['url'])
    if not re.fullmatch(re.escape(ORIGIN) + rf'/(?:[^/?#]+/)*assets/(?:fm1|smk37)/{digest}\.bin', package):
        raise ValueError(f'Unexpected package URL for {name}: {package}')
    if factory:
        # Preserve the vendor's product suffix (e.g. _016) in the catalog version.
        version = 'V' + product.rsplit('_', 1)[1]
    return {
        'id': entry_id, 'name': name, 'author': 'M-VAVE', 'version': version,
        'sha256': digest, 'product': product, 'chip': 'unknown', 'kind': ['synth', 'stock'],
        'site': site, 'pkg': package,
    }


def refresh(output, cache_dir=CACHE_DIR, offline=False):
    fetch = Fetcher(cache_dir, offline)
    site, manifest = workbench_manifest(fetch, ORIGIN + '/fm1-workbench')
    entries = [firmware('fm1', 'FM-1 OPEN', site, manifest, 'FM-1')]
    factory = []
    _, models = fetch_page(fetch, ORIGIN + '/smk37-workbench')
    for model in ('pro', 'elite'):
        link = re.search(rf'href="(\./releases/smk37/[^/"?#]+/{model}/smk37-workbench\.html)"', models)
        if not link:
            raise ValueError(f'Missing SMK-37 {model} workbench link')
        site, manifest = workbench_manifest(fetch, urljoin(ORIGIN + '/', link[1]))
        product = f'SMK-37 {model.title()}'
        if manifest.get('model') != model or manifest['stock'].get('model') != model:
            raise ValueError(f'Unexpected model in {site}')
        entries.append(firmware(model, product + ' OPEN', site, manifest, product))
        stock = manifest['stock']
        factory.append(firmware(f'{model}-{stock["release_version"].lower()}',
                                product + ' Factory', site, stock, product, factory=True))
    entries.extend(factory)

    if output.exists() and json.loads(output.read_bytes())['firmwares'] == entries:
        return
    catalog = {'updated': datetime.now(timezone.utc).date().isoformat(), 'firmwares': entries}
    atomic_write(output, json.dumps(catalog, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('official/mvave-open.json'))
    parser.add_argument('--cache-dir', type=Path, default=CACHE_DIR)
    parser.add_argument('--offline', action='store_true', help='Use cached workbench pages and scripts')
    args = parser.parse_args()
    refresh(args.output, args.cache_dir, args.offline)
    print(f'Refreshed: {args.output}')


if __name__ == '__main__':
    main()
