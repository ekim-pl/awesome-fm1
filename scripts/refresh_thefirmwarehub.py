#!/usr/bin/env python3
"""Save the upstream The Firmware Hub catalog for publication on GitHub Pages."""

import argparse
import json
from pathlib import Path

from aggregate_third_party import HUB, Fetcher, atomic_write, firmware_rows


def refresh(output, cache_dir=Path('.cache/fm1-catalog'), offline=False):
    source = Fetcher(cache_dir, offline).get(HUB)['text']
    firmware_rows(json.loads(source), 'The Firmware Hub')
    atomic_write(output, source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('tfh/catalog.json'))
    parser.add_argument('--cache-dir', type=Path, default=Path('.cache/fm1-catalog'))
    parser.add_argument('--offline', action='store_true', help='Use the cached catalog')
    args = parser.parse_args()
    refresh(args.output, args.cache_dir, args.offline)
    print(f'Written: {args.output}')


if __name__ == '__main__':
    main()
