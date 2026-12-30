"""Inspect external FWSC packages and build the automatic part of catalog.json."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from http.client import HTTPException
from urllib.error import HTTPError
import json
import os
import re
from urllib.parse import urljoin

from jsonschema import ValidationError

import catalog
from aggregate_third_party import atomic_write
from import_publishers import ASSET_HOSTS, fetch_publisher_page, utc_now
from refresh_mutant_cloud import artwork_url, publisher_release, unique_packages
import repository
import shrub

ROOT = repository.ROOT
HUB = 'https://thefirmwarehub.com/'
REPO = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
HOSTS = {'thefirmwarehub.com', 'raw.githubusercontent.com', 'shrub.audio',
         'baudgirl.com', 'dx7.designburgapps.com', 'melodee.fm1.waveloop.app',
         'fn-acid.netlify.app', 'fm1-redacted-installer.xrhetor.chatgpt.site',
         'yms-file-store.oss-cn-hongkong.aliyuncs.com'}


def origins(url, repo):
    parts = repository.https(url)
    host = parts.hostname
    if (parts.query or not parts.path.lower().endswith('.fwsc')
            or re.search(r'%(?:2e|2f|5c|25|(?![a-f0-9]{2}))|[<>|"{}^\[\]`]', url, re.I)
            or any(p in ('.', '..') for p in parts.path.split('/'))):
        raise ValueError('Invalid package path')
    if host == 'github.com':
        # Release tags may contain slashes (e.g. wavegraph-fm1/v0.2.0).
        if not repo or not re.fullmatch('/' + re.escape(repo) + r'/releases/download/(?:[^/]+/)+[^/]+',
                                        parts.path, re.I):
            raise ValueError('Release outside the declared repository')
        return ASSET_HOSTS
    if host == 'raw.githubusercontent.com' and not (
            repo and parts.path.lower().startswith('/' + repo.lower() + '/')):
        raise ValueError('Raw file outside the declared repository')
    if host == 'thefirmwarehub.com' and not parts.path.startswith('/fw/'):
        raise ValueError('Unexpected Hub path')
    if host not in HOSTS and not re.fullmatch(r'[a-z0-9-]+\.github\.io', host):
        raise ValueError('Unknown package host')
    return {host}


def candidates(source, rows):
    for item in rows:
        if item.get('active') is False:
            continue
        if item.get('pkg'):
            yield source, item
        if source != 'third-party':
            continue
        for record in item.get('catalog_meta', {}).get('collection', []):
            repo = record.get('repo')
            releases = [a for a in record.get('upstream_releases') or []
                        if str(a.get('url')).lower().endswith('.fwsc') and a.get('tag')]
            if not repo or not releases:
                continue
            # Keep all device variants of the latest release, excluding historical builds.
            latest = max(releases, key=lambda a: a.get('published') or '')['tag']
            for asset in releases:
                if asset['tag'] != latest:
                    continue
                tag = str(latest)
                filename = asset['name'].replace(tag, '').replace(tag.lstrip('v'), '')
                key = sha256(f'{repo.lower()}/{filename}'.encode()).hexdigest()[:20]
                yield source, dict(id=key, repo=repo, author=item.get('author'), name=item['name'],
                                   version=tag, pkg=asset['url'], size=asset.get('size'),
                                   beta=asset.get('prerelease'), published=asset.get('published'))


def normalize(source, item):
    repo = item.get('repo') or ''
    if repo and (not REPO.fullmatch(repo) or set(repo.split('/')) & {'.', '..'}):
        raise ValueError('Invalid repository')
    url = urljoin(HUB, item['pkg']) if source == 'tfh' else item['pkg']
    origins(url, repo)
    row = {k: item[k] for k in ('name', 'author', 'version', 'kind', 'date', 'published',
                               'size', 'product', 'sha256') if item.get(k) is not None}
    row.update(id=f"{source}-{item['id']}", pkg=url, repo=repo or None,
               beta=bool(item.get('beta')), chip='unknown', origin=source)
    if not row['name'].strip() or not 960 <= row['size'] <= shrub.MAX_PACKAGE:
        raise ValueError('Invalid metadata')
    if source != 'third-party' and not (row.get('sha256') and row.get('product')):
        raise ValueError('Missing identity')
    if repo:
        row['site'] = 'https://github.com/' + repo
    if source == 'mutant' and (card := artwork_url(item)):
        row['card'] = card
    return row


def verify(row):
    raw = fetch_publisher_page(row['pkg'], origins(row['pkg'], row['repo']),
                               shrub.MAX_PACKAGE, 'application/octet-stream')
    digest = sha256(raw).hexdigest()
    if len(raw) != row['size'] or row.get('sha256', digest) != digest:
        raise ValueError('Size or digest mismatch')
    product = shrub.inspect(raw)
    if row.get('product', product) != product:
        raise ValueError('Product mismatch')
    return dict(row, product=product, sha256=digest)


def refresh(inputs, previous, blocked, workers=5, *, publisher_only=()):
    old = {r['id']: r for r in previous}
    counts = Counter()
    pending = {}
    seen = set()
    alternatives = {}
    for source, items in inputs.items():
        for label, item in candidates(source, items):
            try:
                row = normalize(label, item)
                prior = old.get(row['id'])
                # Keep an inspected publisher URL when a feed still lists its mirror.
                if (prior and not publisher_release(row) and publisher_release(prior)
                        and all(row.get(k) == prior[k] for k in ('sha256', 'product', 'size', 'repo'))):
                    origins(prior['pkg'], row['repo'])
                    row['pkg'] = prior['pkg']
            except (ValueError, KeyError, TypeError, AttributeError):
                counts['invalid metadata or URL'] += 1
                continue
            key = row['id']
            identity = row.get('sha256') or row['pkg']
            if ((row['repo'] or '').lower() in publisher_only
                    or identity in blocked or row['pkg'] in seen or key in pending):
                counts['duplicate or excluded'] += 1
                continue
            if identity in seen:
                alternatives.setdefault(identity, []).append(row)
                seen.add(row['pkg'])
                counts['duplicate or excluded'] += 1
                continue
            seen.update((identity, row['pkg']))
            pending[key] = row

    def inspect(row):
        prior = old.get(row['id'])
        try:
            if prior and all(row.get(k, prior[k]) == prior[k] for k in
                             ('pkg', 'size', 'product', 'sha256', 'repo')) and (
                                 row.get('sha256') or row.get('published') == prior.get('published')):
                result = dict(row, product=prior['product'], sha256=prior['sha256'])
            else:
                result = verify(row)
            catalog.validate({'updated': 'check', 'firmwares': [result]})
            if result['sha256'] in blocked:
                return None, 'duplicate or excluded'
            if prior and prior['sha256'] != result['sha256']:
                if (prior['repo'] != result['repo'] or
                        prior['product'].split('_')[0] != result['product'].split('_')[0] or
                        not catalog.newer(result, prior)):
                    return prior, 'ambiguous update retained'
            return result, 'accepted'
        except HTTPError as error:
            return prior, f'HTTP {error.code}'
        except (OSError, HTTPException):
            return prior, 'network error'
        except (ValueError, ValidationError):
            return prior, 'invalid metadata or package'

    def inspect_with_fallback(row):
        choices = [row, *alternatives.get(row.get('sha256'), [])]
        choices.sort(key=publisher_release, reverse=True)
        result, status = inspect(choices[0])
        if result is None:
            for alternative in choices[1:]:
                replacement, _ = inspect(alternative)
                if replacement and replacement['sha256'] == row['sha256']:
                    return replacement, 'accepted via alternate source'
        return result, status

    # Discovery assets may have no digest until after inspection.
    accepted = []
    with ThreadPoolExecutor(workers) as pool:
        for number, (result, status) in enumerate(pool.map(inspect_with_fallback, pending.values()), 1):
            if number % 100 == 0:
                print(f'Processed {number}/{len(pending)} packages', flush=True)
            counts[status] += 1
            if result and result['sha256'] not in blocked:
                accepted.append(result)
    unique = unique_packages(accepted)
    counts['duplicate after inspection'] = len(accepted) - len(unique)
    chips = catalog.chip_index(inputs)
    return [catalog.with_chip(row, chips) for row in sorted(unique, key=lambda r: r['id'])], counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chips-only', action='store_true',
                        help='Update flash chip metadata from local snapshots without downloading packages')
    args = parser.parse_args()
    path = ROOT / 'imports/verified.json'
    previous = repository.read(path) if path.exists() else {'firmwares': []}
    index = repository.build_index()
    sources = catalog.CHIP_SOURCES if args.chips_only else (*catalog.CHIP_SOURCES, 'third-party')
    inputs = {name: repository.read(ROOT / name / 'catalog.json')['firmwares'] for name in sources}
    if not all(inputs.values()):
        raise ValueError('Empty source snapshot')
    if args.chips_only:
        chips = catalog.chip_index(inputs)
        rows = [catalog.with_chip(row, chips) for row in previous['firmwares']]
        counts = Counter()
    else:
        rows, counts = refresh(inputs, previous['firmwares'], catalog.exclusions(index['projects']),
                               publisher_only=catalog.publisher_only_repositories(ROOT))
    if not rows or len(rows) < len(previous['firmwares']) * 0.9:
        raise ValueError(f'Unexpected loss of imports: {counts}')
    if rows != previous['firmwares']:
        data = {'updated': utc_now(), 'firmwares': rows}
        catalog.validate(data)
        atomic_write(path, repository.encode(data).decode())
    current = repository.read(ROOT / 'catalog.json')['firmwares']
    before = {r['id']: r.get('sha256') for r in current}
    old_chips = {r['id']: r.get('chip') for r in current}
    repository.export_legacy(index)
    published = repository.read(ROOT / 'catalog.json')['firmwares']
    after = {r['id']: r.get('sha256') for r in published}
    counts.update(added=len(after.keys() - before.keys()), removed=len(before.keys() - after.keys()),
                  updated=sum(before[k] != after[k] for k in before.keys() & after.keys()), total=len(after))
    counts.update(Counter(row.get('origin', 'reviewed') for row in published))
    counts['chip changes'] = sum(r['id'] in old_chips and old_chips[r['id']] != r.get('chip') for r in published)
    report = json.dumps(counts, indent=2)
    print(report)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
            print('### Main catalog\n```json\n' + report + '\n```', file=summary)


if __name__ == '__main__':
    main()
