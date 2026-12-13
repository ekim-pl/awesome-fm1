"""Population and public contract for the FM-1 repository index."""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from scripts.aggregate_third_party import repo_name

SOURCES = ("catalog.json", "tfh/catalog.json", "mutant/catalog.json", "third-party/catalog.json")
LIMIT = 2 * 1024 * 1024
SCHEMA = Path(__file__).resolve().parents[1] / "schema/popularity.schema.json"
VALIDATOR = Draft202012Validator(json.loads(SCHEMA.read_text()))


def inventory(root):
    sources = {}
    for path in SOURCES:
        doc = json.loads((root / path).read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or not isinstance(doc.get("firmwares"), list):
            raise ValueError(f"Invalid catalog: {path}")
        counts = Counter()
        skipped = 0
        for row in doc["firmwares"]:
            try:
                key = repo_name(row.get("repo") if isinstance(row, dict) else None)
                if key.split("/")[1] in (".", ".."):
                    raise ValueError
            except ValueError:
                skipped += 1
            else:
                counts[key] += 1
        sources[path] = (counts, skipped)
    return sources


def collect_repos(root: Path) -> list[str]:
    return sorted({name for counts, _ in inventory(root).values() for name in counts})


def serialize(doc):
    return json.dumps(doc, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"


def validate_index(doc: dict) -> None:
    if len(serialize(doc).encode()) > LIMIT:
        raise ValueError("Popularity index exceeds 2 MiB")
    try:
        VALIDATOR.validate(doc)
    except ValidationError as exc:
        raise ValueError(f"Invalid index at {exc.json_path}") from exc
    updated = datetime.fromisoformat(doc["updated"])
    repos = doc["repositories"]
    for row in repos.values():
        if datetime.fromisoformat(row["observedAt"]) > updated:
            raise ValueError("Future observation")
        for field in ("stars", "forks", "downloads"):
            if row[field] is not None and type(row[field]) is not int:
                raise ValueError("Expected integer counter")
    for alias, target in doc["aliases"].items():
        if alias in repos or target not in repos:
            raise ValueError("Invalid alias")
