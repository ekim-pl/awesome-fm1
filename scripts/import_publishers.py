"""Prepare candidate release changes for review. Run from a clean branch."""
import argparse
import base64
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import time
from urllib.error import URLError
from urllib.parse import quote, urldefrag, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from jsonschema import ValidationError

import repository
import shrub

ROOT = repository.ROOT
ASSET_HOSTS = {'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'}


def fetch_publisher_page(url, hosts, limit, accept, *, revalidate=False):
    def check(address):
        if repository.https(address).hostname not in hosts:
            raise ValueError(f'Unexpected publisher host: {address!r}')

    class Redirects(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            check(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    check(url)
    request = Request(url, headers={'Accept': accept, 'User-Agent': 'AwesomeFM1 catalog updater'})
    if revalidate:
        request.add_header('Cache-Control', 'no-cache')
    token = os.environ.get('GH_TOKEN')
    if token and repository.https(url).hostname == 'api.github.com' and accept == 'application/vnd.github+json':
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    with build_opener(Redirects()).open(request, timeout=30) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Publisher response exceeds size limit')
    return data


def github_fetch(url, hosts, limit, accept):
    return fetch_publisher_page(url, hosts, limit, accept)


def utc_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def inspect_artifact(raw, current, url, upstream, evidence, observed_at, mutable, *, transition=None):
    product = shrub.inspect(raw)
    digest = hashlib.sha256(raw).hexdigest()
    if transition is not None:
        if digest != transition['sha256']:
            raise ValueError('Package SHA-256 differs from the verified product transition')
        expected_product = transition['product']
    else:
        expected_product = current['product']
    if product != expected_product:
        raise ValueError(f'Unexpected package identity: {product}')
    return {
        'id': current['id'], 'format': 'fwsc', 'url': url, 'size': len(raw),
        'sha256': digest, 'product': product, 'legacyChip': 'unknown',
        'upstream': upstream, 'mutable': mutable, 'available': True, 'evidence': evidence,
        'inspection': {'checkedAt': observed_at, 'method': 'fwsc-structure-crc'},
    }


def add_release(project, release):
    artifact, = release['artifacts']
    if any(artifact['sha256'] == row['sha256'] for old in project['releases'] for row in old['artifacts']):
        raise ValueError(f"{project['id']}: different release ID with previously reviewed bytes")
    if any(artifact['sha256'] == row['sha256'] for row in project.get('withdrawals', [])):
        raise ValueError(f"{project['id']}: candidate matches a withdrawn hash")
    if artifact['mutable']:
        for old in project['releases']:
            for row in old['artifacts']:
                if row['mutable'] and row['url'] == artifact['url']:
                    row['available'] = False
    project['releases'].append(release)
    project['updated'] = artifact['inspection']['checkedAt']


def select_release(project, release):
    artifact, = release['artifacts']
    project['recommended'] = {'release': release['id'], 'artifact': artifact['id']}


def verify_same_asset(previous, observed):
    for field in ('sha256', 'size', 'product', 'url'):
        if previous[field] != observed[field]:
            raise ValueError(f'Reviewed release asset changed ({field}); investigate manually')
    previous_upstream = previous['upstream']
    if previous_upstream.get('assetId') != observed['upstream'].get('assetId'):
        raise ValueError('Reviewed GitHub asset ID changed; investigate manually')


def import_shrub(project, observed_at, proposed):
    release, current = repository.recommended(project)
    metadata, url, raw = shrub.observe()
    version = metadata['firmware']
    proposed.append(version)
    artifact = inspect_artifact(
        raw, current, url, {'type': 'direct', 'commit': metadata['commit'], 'dirty': metadata['dirty']},
        [shrub.BUILD, shrub.INSTALL], observed_at, mutable=True,
    )
    for old in project['releases']:
        if old['id'] == version:
            previous, = (row for row in old['artifacts'] if row['id'] == current['id'])
            # The editor build can change while serving the same FM-1 package.
            # Keep the commit recorded when these bytes were first inspected.
            verify_same_asset(previous, artifact)
            if old['id'] != release['id']:
                raise ValueError('Publisher is serving an older reviewed SHRUB version')
            return
    new = {'id': version, 'version': version, 'channel': release['channel'], 'artifacts': [artifact]}
    add_release(project, new)
    select_release(project, new)


def import_github(project, config, observed_at, proposed):
    recommended, current = repository.recommended(project)
    repo = config['repository']
    if repo != current['upstream'].get('repository'):
        raise ValueError('Importer repository differs from reviewed project provenance')
    endpoint = f'https://api.github.com/repos/{repo}/releases?per_page=100'
    listing = json.loads(github_fetch(endpoint, {'api.github.com'}, 4 * 1024 * 1024,
                                     'application/vnd.github+json'))
    tag_pattern = re.compile(config.get('tagPattern', r'.+'))
    releases = {row['tag_name']: row for row in listing
                if not row['draft'] and row['published_at'] and tag_pattern.fullmatch(row['tag_name'])}
    anchor = current['upstream']['tag']
    if anchor not in releases:
        raise ValueError(f'{repo}: reviewed tag {anchor} missing from the recent release list')
    anchor_time = repository.utc(releases[anchor]['published_at'])
    reviewed = {row['id']: row for row in project['releases']}
    latest = None
    for tag, row in sorted(releases.items(), key=lambda pair: (pair[1]['published_at'], pair[0])):
        published = repository.utc(row['published_at'])
        if tag != anchor and published <= anchor_time:
            continue
        version = tag.removeprefix('v')
        template = config['assetTemplate']
        matches = []
        for asset in row['assets']:
            digest = re.fullmatch(r'sha256:([0-9a-f]{64})', asset.get('digest') or '')
            if '{sha8}' in template and not digest:
                continue
            name = template.format(version=version, sha8=digest[1][:8] if digest else '')
            if asset['name'] == name and asset['state'] == 'uploaded':
                matches.append(asset)
        proposed.append(version)
        if len(matches) != 1:
            raise ValueError(f'{repo}@{tag}: expected exactly one asset matching {template}')
        asset = matches[0]
        name = asset['name']
        url = asset['browser_download_url']
        if repository.check_github_url(url, repo, tag) != name:
            raise ValueError('GitHub asset URL and configured filename differ')
        existing = reviewed.get(tag)
        digest = asset.get('digest')
        channel = 'beta' if row['prerelease'] else 'stable'
        if existing:
            previous, = (item for item in existing['artifacts'] if item['id'] == current['id'])
        if (not existing or digest != f"sha256:{previous['sha256']}" or asset['size'] != previous['size']
                or url != previous['url'] or str(asset['id']) != previous['upstream']['assetId']):
            raw = github_fetch(url, ASSET_HOSTS, shrub.MAX_PACKAGE, 'application/octet-stream')
            upstream = {'type': 'github-release', 'repository': repo, 'tag': tag, 'assetId': str(asset['id'])}
            evidence = [f'https://github.com/{repo}/releases/tag/{quote(tag, safe="")}']
            artifact = inspect_artifact(
                raw, previous if existing else current, url, upstream, evidence, observed_at, mutable=False,
                transition=None if existing else config.get('productTransitions', {}).get(tag),
            )
            if len(raw) != asset['size'] or (digest and digest != f"sha256:{artifact['sha256']}"):
                raise ValueError('GitHub API metadata does not match downloaded bytes')
            # Re-read the exact asset after downloading from its potentially reusable URL.
            after = json.loads(github_fetch(
                f'https://api.github.com/repos/{repo}/releases/assets/{int(asset["id"])}',
                {'api.github.com'}, 64 * 1024, 'application/vnd.github+json'))
            fields = ('id', 'name', 'state', 'size', 'digest', 'browser_download_url', 'updated_at')
            if any(after.get(field) != asset.get(field) for field in fields):
                raise ValueError(f'{repo}@{tag}: release asset changed during download')
            if existing:
                verify_same_asset(previous, artifact)
        if existing:
            if existing['channel'] != channel:
                existing['channel'] = channel
                project['updated'] = observed_at
                if (tag != anchor and channel == 'stable' and len(existing['artifacts']) == 1
                        and previous['available'] and not any(
                            entry['sha256'] == previous['sha256'] for entry in project.get('withdrawals', []))):
                    latest = existing
            continue
        release = {'id': tag, 'version': version, 'channel': channel,
                   'publishedAt': row['published_at'], 'artifacts': [artifact]}
        add_release(project, release)
        if release['channel'] == 'stable' or recommended['channel'] == 'beta':
            latest = release
    if latest:
        select_release(project, latest)


class MissingInstallerMetadata(ValueError):
    pass


class ReviewedInstallerUnavailable(ValueError):
    """The previously verified installer could not be inspected this run."""


def inspect_installer(html, project_id):
    # Read only the firmware field. Installers may also contain stock and sound banks.
    elite = project_id in {'danzai-bangbang-smk37', 'danzai-kirakira-smk37'}
    if elite:
        # Elite installers use a JS object with unquoted keys and a separate sound bank.
        match = re.search(
            r'\bconst\s+META\s*=\s*\{\s*product:\s*"([^"]+)",\s*version:\s*"([^"]+)",\s*pkg:\s*"([^"]+)"',
            html,
        )
        if not match:
            raise MissingInstallerMetadata(f'Missing installer metadata ({len(html)} characters)')
        meta = {'product': match[1], 'version': match[2]}
        encoded = match[3]
    else:
        meta_start = re.search(r'\bconst\s+meta\s*=\s*', html)
        if not meta_start:
            raise MissingInstallerMetadata(f'Missing installer metadata ({len(html)} characters)')
        meta, _ = json.JSONDecoder().raw_decode(html, meta_start.end())
        if project_id == 'danzai-ghost' and meta['version'] == '1.12 dev':
            # The public installer and its URL both identify this build as 1.12.
            meta['version'] = '1.12'
    if project_id in {'danzai-intrepid', 'danzai-streets', 'danzai-the-last-dj-synth',
                      'danzai-ghost', 'danzai-kirakira', 'danzai-mangla', 'danzai-xmas'}:
        prefix = 'data:application/octet-stream;base64,'
        if not meta['pkg'].startswith(prefix):
            raise ValueError(f'{project_id}: expected embedded firmware data URL')
        encoded = meta['pkg'][len(prefix):]
    elif not elite:
        pattern = (r'\bconst\s+FW_B64\s*=\s*"([^"]+)"' if project_id == 'danzai-sampla'
                   else r'<script\b[^>]*\bid="fw-data"[^>]*>([^<]+)</script>')
        matches = re.findall(pattern, html)
        if len(matches) != 1:
            raise ValueError('Expected exactly one embedded firmware field')
        encoded, = matches
    raw = base64.b64decode(''.join(encoded.split()), validate=True)
    product = shrub.inspect(raw)
    digest = hashlib.sha256(raw).hexdigest()
    target = 'SMK-37 Elite' if elite else 'FM-1'
    if product != meta['product'] or not re.fullmatch(target + r'_[0-9]+', product):
        raise ValueError('Installer product differs from FWSC identity')
    if 'sha256' in meta and digest != meta['sha256']:
        raise ValueError('Installer firmware SHA-256 mismatch')
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+', meta['version']):
        raise ValueError('Unexpected installer version')
    return {'version': meta['version'], 'product': product, 'size': len(raw), 'sha256': digest}, raw


def import_danzai_installer(project, observed_at, proposed):
    site = project['links']['site']
    hosts = {'danzaimusic.com'}
    page = repository.https(site)
    if page.hostname not in hosts or not re.fullmatch(r'/firmware/[a-z0-9]+(?:-[a-z0-9]+)*/', page.path):
        raise ValueError('Expected an official DanZai firmware page')
    installer_name = project['name'].replace(' ', '-')
    versioned_path = re.compile(
        re.escape(page.path + installer_name) + r'-([0-9]+(?:\.[0-9]+)+)-Installer\.html',
        re.IGNORECASE,
    )
    installer_path = {'danzai-kirakira': 'fm1/', 'danzai-kirakira-smk37': 'smk37/'}.get(project['id'], 'install/')
    installers = {}

    def add_installer(href):
        url = urldefrag(urljoin(site, href)).url
        if urlsplit(url).netloc != page.netloc or not url.startswith('https://'):
            return
        parts = repository.https(url)
        if parts.query:
            return
        match = versioned_path.fullmatch(parts.path)
        if match:
            installers[url] = tuple(map(int, match[1].split('.')))
        elif parts.path == page.path + installer_path:
            installers[url] = ()

    class Links(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag == 'a' and (href := dict(attrs).get('href')):
                add_installer(href)

    parser = Links()
    parser.feed(fetch_publisher_page(site, hosts, 1024 * 1024, 'text/html').decode('utf-8'))
    parser.close()
    previous = project.get('extensions', {}).get('embeddedFirmware')
    reviewed_url = project['links'].get('install')
    use_reviewed = not installers and previous is not None and reviewed_url is not None
    if use_reviewed:
        add_installer(reviewed_url)
    if not installers:
        raise ValueError('No official DanZai installer link found')
    latest = max(installers.values())
    matches = [url for url, version in installers.items() if version == latest]
    if len(matches) != 1:
        raise ValueError('Multiple links for the latest DanZai installer')
    url, = matches
    # Metadata can be near the end of a multi-megabyte installer.
    for attempt in range(3):
        html = fetch_publisher_page(url, hosts, 20 * 1024 * 1024, 'text/html', revalidate=attempt > 0)
        try:
            metadata, _ = inspect_installer(html.decode('utf-8'), project['id'])
            break
        except MissingInstallerMetadata as error:
            if attempt == 2:
                if previous is not None and url == reviewed_url:
                    raise ReviewedInstallerUnavailable(str(error)) from error
                raise
            time.sleep(2 ** attempt)
    version = tuple(map(int, metadata['version'].split('.')))
    if latest and latest != version:
        raise ValueError('Installer version differs from the version in the URL')
    if use_reviewed and metadata != previous:
        raise ValueError('DanZai installer is missing from the publisher page and reviewed firmware has changed')
    if previous:
        if version < tuple(map(int, previous['version'].split('.'))):
            raise ValueError('Installer version went backwards')
        if previous['version'] == metadata['version'] and previous != metadata:
            raise ValueError('Reviewed embedded firmware changed within the same version')
    proposed.append(metadata['version'])
    if previous != metadata or url != project['links'].get('install'):
        project.setdefault('extensions', {})['embeddedFirmware'] = metadata
        project['links']['install'] = url
        project['updated'] = max(project['updated'], observed_at)


def import_exs_mt4(project, config, observed_at, proposed):
    site = 'https://exsiderurgica.github.io/turing-groovebox-site/mt4/'
    hosts = {'exsiderurgica.github.io'}
    html = fetch_publisher_page(site, hosts, 1024 * 1024, 'text/html').decode('utf-8')
    version_match = re.search(r'<title>EXS/MT4 V([0-9]+(?:\.[0-9]+)+) GOLD\s*/', html)
    scripts = re.findall(r"""<script\b[^>]*\ssrc=["'](\./flash\.mjs(?:\?[\w.=-]+)?)["']""", html)
    if not version_match or len(scripts) != 1:
        raise ValueError('EXS/MT4 GOLD version or installer script not found')
    version = version_match[1]
    script_url = urljoin(site, scripts[0])
    script = fetch_publisher_page(script_url, hosts, 1024 * 1024, 'text/javascript').decode('utf-8')
    package = re.search(
        r"""^\s*const NAME\s*=\s*['"](EXS_MT4_P([0-9]+)_V[0-9]+(?:\.[0-9]+)*_GOLD\.fwsc)['"]\s*;""",
        script, re.MULTILINE,
    )
    digest = re.search(r"""^\s*const SHA\s*=\s*['"]([0-9a-f]{64})['"]\s*;""", script, re.MULTILINE)
    if not package or not digest:
        raise ValueError('EXS/MT4 installer package name or SHA-256 not found')

    release_id = f'v{version}-p{package[2]}'
    proposed.append(version)
    previous, current = repository.recommended(project)
    if release_id != previous['id']:
        previous_build = int(previous['id'].rsplit('-p', 1)[1])
        previous_version = tuple(map(int, previous['version'].split('.')))
        if int(package[2]) <= previous_build or tuple(map(int, version.split('.'))) < previous_version:
            raise ValueError('EXS/MT4 release version or build went backwards or reused an existing build')

    url = urljoin(site, package[1])
    raw = fetch_publisher_page(url, hosts, shrub.MAX_PACKAGE, 'application/octet-stream')
    if hashlib.sha256(raw).hexdigest() != digest[1]:
        raise ValueError('EXS/MT4 package SHA-256 does not match the installer')
    artifact = inspect_artifact(raw, current, url, {'type': 'direct'},
                                [site, script_url], observed_at, mutable=True,
                                transition=None if release_id == previous['id']
                                else config.get('productTransitions', {}).get(release_id))
    if release_id == previous['id']:
        verify_same_asset(current, artifact)
        return
    release = {'id': release_id, 'version': version, 'channel': 'stable', 'artifacts': [artifact]}
    add_release(project, release)
    select_release(project, release)


def import_baudgirl(project, observed_at, proposed):
    site = project['links']['install']
    hosts = {'baudgirl.com'}
    html = fetch_publisher_page(site, hosts, 1024 * 1024, 'text/html').decode()
    manifests = re.findall(r'<script\b[^>]*\sid="fi-releases"[^>]*>(.*?)</script>', html, re.S)
    if len(manifests) != 1:
        raise ValueError('Expected one Baud Girl release manifest')
    current = [row for row in json.loads(manifests[0]) if row['current'] is True]
    if len(current) != 1:
        raise ValueError('Expected one current Baud Girl release')
    row, = current
    device, prefix = {'baudgirl-fm1-va': ('fm1', 'FM-1'),
                      'baudgirl-smk37-va': ('smk37', 'SMK-37+VA')}[project['id']]
    product = row['version']
    if (row['device'] != device or not re.fullmatch(re.escape(prefix) + r'_[0-9]+', product)
            or int(product.split('_')[1]) != row['n'] or type(row['beta']) is not bool):
        raise ValueError('Unexpected device or version in Baud Girl manifest')
    version = str(row['n'])
    proposed.append(version)
    url = urljoin(site, row['file'])
    if not urlsplit(url).path.endswith('.fwsc'):
        raise ValueError('Expected a direct FWSC link')
    raw = fetch_publisher_page(url, hosts, shrub.MAX_PACKAGE, 'application/octet-stream')
    artifact = inspect_artifact(raw, {'id': 'default', 'product': product}, url, {'type': 'direct'},
                                [site], observed_at, mutable=False)
    if artifact['sha256'] != row['sha256']:
        raise ValueError('Baud Girl package SHA-256 differs from the release manifest')
    channel = 'beta' if row['beta'] else 'stable'
    published = row['date'] + 'T00:00:00Z'
    choice = repository.recommended(project)
    if choice:
        previous, reviewed = choice
        if int(previous['version']) > row['n']:
            raise ValueError('Baud Girl current version went backwards')
        if previous['version'] == version:
            verify_same_asset(reviewed, artifact)
            if (previous['channel'], previous['publishedAt']) != (channel, published):
                raise ValueError('Reviewed Baud Girl release metadata changed')
            return
    release = {'id': product, 'version': version, 'channel': channel,
               'publishedAt': published, 'artifacts': [artifact]}
    add_release(project, release)
    select_release(project, release)


def prepare(index, config, selected, observed_at):
    missing = selected - {project['id'] for project in index['projects']}
    if missing:
        raise ValueError(f'Publisher configuration refers to missing projects: {sorted(missing)}')

    changed = []
    results = []
    for position, original in enumerate(index['projects']):
        project_id = original['id']
        if project_id not in selected:
            continue
        choice = repository.recommended(original)
        proposed = []
        result = {'project': project_id, 'previousVersion': choice[0]['version'] if choice else None,
                  'observedVersions': proposed}
        results.append(result)
        settings = config[project_id]
        if settings['type'] == 'danzai-installer':
            previous = original.get('extensions', {}).get('embeddedFirmware', {})
            result.update(previousVersion=previous.get('version'), previousInstaller=original['links'].get('install'))
        elif choice is None:
            result.update(status='skipped', reason='No curator recommendation')
            continue
        project = deepcopy(original)
        try:
            if settings['type'] == 'baudgirl':
                import_baudgirl(project, observed_at, proposed)
            elif settings['type'] == 'shrub':
                import_shrub(project, observed_at, proposed)
            elif settings['type'] == 'exs-mt4':
                import_exs_mt4(project, settings, observed_at, proposed)
            elif settings['type'] == 'github-release':
                import_github(project, settings, observed_at, proposed)
            elif settings['type'] == 'danzai-installer':
                import_danzai_installer(project, observed_at, proposed)
            else:
                raise ValueError(f"Unknown importer type: {settings['type']}")
            candidate = {**index, 'projects': index['projects'].copy(),
                         'updated': max(index['updated'], project['updated'])}
            candidate['projects'][position] = project
            repository.validate(candidate)
            repository.catalog.validate(repository.legacy_component(project))
        except ReviewedInstallerUnavailable as error:
            result.update(status='deferred', reason=str(error))
            continue
        except (OSError, URLError, ValueError, TypeError, KeyError, AttributeError, ValidationError) as error:
            reason = error.message if isinstance(error, ValidationError) else str(error)
            result.update(status='rejected', reason=reason)
            continue
        result['status'] = 'updated' if project != original else 'current'
        if settings['type'] == 'danzai-installer':
            result['installer'] = project['links']['install']
        else:
            release, artifact = repository.recommended(project)
            result.update(proposedVersion=release['version'], artifact=artifact)
        if project != original:
            index.update(candidate)
            changed.append(project)
    repository.validate(index)
    repository.catalog.combine([repository.legacy_component(project) for project in index['projects']])
    return changed, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', nargs='*', help='Import only the given configured project IDs')
    parser.add_argument('--report', type=Path, help='Write a JSON report, including rejected imports')
    args = parser.parse_args()
    index = repository.build_index()
    repository.export_legacy(index, check=True)
    config = repository.read(ROOT / 'config/publishers.json')
    unknown = set(args.project) - config.keys()
    if unknown:
        parser.error(f'No importer configured for {", ".join(sorted(unknown))}')
    observed_at = utc_now()
    changed, results = prepare(index, config, set(args.project or config), observed_at)
    report = {'observedAt': observed_at, 'publishers': results}
    if args.report:
        args.report.write_bytes(repository.encode(report))
    for result in results:
        print(json.dumps({key: value for key, value in result.items() if key != 'artifact'}))
    for project in changed:
        path = ROOT / 'projects' / f"{project['id']}.json"
        path.write_bytes(repository.encode(project))
    if changed:
        repository.export_legacy(index)
    return int(any(row['status'] == 'rejected' for row in results))


if __name__ == '__main__':
    raise SystemExit(main())
