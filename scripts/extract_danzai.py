"""Extract a reviewed FWSC from its official DanZai browser installer."""
import argparse
from pathlib import Path

import repository
from import_publishers import fetch_publisher_page, inspect_installer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    publishers = repository.read(repository.ROOT / 'config' / 'publishers.json')
    parser.add_argument('project', choices=sorted(
        project_id for project_id, settings in publishers.items() if settings['type'] == 'danzai-installer'
    ))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    project = repository.read(repository.ROOT / 'projects' / (args.project + '.json'))
    html = fetch_publisher_page(project['links']['install'], {'danzaimusic.com'}, 20 * 1024 * 1024, 'text/html')
    metadata, raw = inspect_installer(html.decode('utf-8'), args.project)
    if metadata != project['extensions']['embeddedFirmware']:
        raise ValueError('Firmware differs from reviewed catalog entry')
    args.output.write_bytes(raw)


if __name__ == '__main__':
    main()
