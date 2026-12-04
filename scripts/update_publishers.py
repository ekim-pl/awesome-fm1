"""Run matching updater scripts for catalogs containing direct-download entries."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    for path in sorted((ROOT / 'catalogs').glob('*.json')):
        catalog = json.loads(path.read_text())
        if not any(item.get('pkg') and not item.get('repo') for item in catalog['firmwares']):
            continue
        updater = ROOT / 'scripts' / (path.stem + '.py')
        if not updater.is_file():
            print(f'No updater for {path.name}; skipped', flush=True)
            continue
        print(f'Updating {path.name} with {updater.name}', flush=True)
        subprocess.run([sys.executable, str(updater)], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
