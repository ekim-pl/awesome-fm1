"""Generate, validate and retain daily popularity snapshots."""

import argparse
import json
import os
import re
import time
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from scripts.aggregate_third_party import atomic_write
from scripts.github_popularity import Client, FetchError, Measurement, fetch_batch, post
from scripts.popularity import LIMIT, collect_repos, inventory, score_repos, serialize, validate_index

PERMANENT = {"private", "missing"}
WEEK = timedelta(days=7)


def check(path):
    raw = path.read_bytes()
    if len(raw) > LIMIT:
        raise ValueError("Oversized index")
    doc = json.loads(raw.decode("utf-8"))
    validate_index(doc)
    rows = doc["repositories"]
    updated = datetime.fromisoformat(doc["updated"])
    for key, score in score_repos(rows).items():
        if rows[key]["score"] != score:
            raise ValueError(f"Incorrect score: {key}")
        if updated - datetime.fromisoformat(rows[key]["observedAt"]) > WEEK:
            raise ValueError(f"Expired observation: {key}")
    return doc


def group(names, results):
    # Prefer the newest complete observation when aliases occupy different batches.
    winners = {}
    for name in sorted(names):
        m = results.get(name)
        if isinstance(m, Measurement):
            if m.node_id not in winners or winners[m.node_id].observed_at < m.observed_at:
                winners[m.node_id] = m
    if len({m.name_with_owner for m in winners.values()}) != len(winners):
        raise ValueError("Conflicting GitHub identities")
    return winners


def counters(m):
    return dict(stars=m.stars, forks=m.forks, downloads=m.downloads, observedAt=m.observed_at)


def build_index(names, results, previous, now) -> tuple[dict, dict]:
    names = sorted(set(names))
    errors = {key: results.get(key, FetchError("absent")) for key in names
              if not isinstance(results.get(key), Measurement)}
    fresh = len(names) - len(errors)
    if not fresh or fresh * 10 < len(names) * 9:
        raise ValueError(f"Insufficient fresh observations: {fresh}/{len(names)}")
    winners = group(names, results)
    if any(now - datetime.fromisoformat(m.observed_at) > WEEK for m in winners.values()):
        raise ValueError("Expired measurement")
    rows = {m.name_with_owner: counters(m) for m in winners.values()}
    aliases = {}
    for key in names:
        if key not in errors:
            target = winners[results[key].node_id].name_with_owner
            if key != target:
                aliases[key] = target

    previous = previous or {}
    permanent = {key for key, error in errors.items() if error.category in PERMANENT}
    for key in sorted(errors.keys() - permanent):
        target = previous.get("aliases", {}).get(key, key)
        old = previous.get("repositories", {}).get(target)
        if not old or target in permanent:
            continue
        target = aliases.get(target, target)
        if target not in rows and now - datetime.fromisoformat(old["observedAt"]) <= WEEK:
            rows[target] = old.copy()
        if target in rows and key != target and key not in rows:
            aliases[key] = target

    for key, score in score_repos(rows).items():
        rows[key]["score"] = score
    doc = dict(schemaVersion=1, algorithmVersion=1, updated=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
               repositories=rows, aliases=aliases)
    validate_index(doc)
    report = dict(inputs=len(names), fresh=fresh, permanent=len(permanent),
                  transient=len(errors) - len(permanent), stale=len(rows) - len(winners),
                  repositories=len(rows), errors=Counter(e.category for e in errors.values()),
                  null=sum(r["downloads"] is None for r in rows.values()),
                  zero=sum(r["downloads"] == 0 for r in rows.values()))
    return doc, report


def publish(root, doc, history):
    validate_index(doc)
    day = date.fromisoformat(doc["updated"][:10])
    folder = root / "history/popularity"
    daily = serialize(history)
    public = serialize(doc)
    atomic_write(folder / f"{day}.json", daily)
    atomic_write(root / "popularity.json", public)
    for path in folder.glob("????-??-??.json"):
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", path.stem) or not path.is_file():
            continue
        try:
            age = day - date.fromisoformat(path.stem)
        except ValueError:
            continue
        if age.days >= 31:
            path.unlink()


def install(root, bundle, destination=None):
    """Validate against the collection tree and optionally publish to a newer tree."""
    doc = check(bundle / "popularity.json")
    history = json.loads((bundle / "history.json").read_text())
    errors = json.loads((bundle / "errors.json").read_text())
    path = root / "popularity.json"
    previous = check(path) if path.exists() else None
    if previous and previous["updated"] >= doc["updated"]:
        raise ValueError("Non-increasing publication time")
    results = {}
    names = collect_repos(root)
    for name in names:
        if name in errors:
            results[name] = FetchError(errors[name])
            continue
        key = doc["aliases"].get(name, name)
        row = history.get(key, {})
        node = row.get("nodeId")
        if not isinstance(node, str) or not node:
            raise ValueError("Missing node ID")
        results[name] = Measurement(node, key, row["stars"], row["forks"],
                                    row["downloads"], row["observedAt"])
    rebuilt, _ = build_index(names, results, previous, datetime.fromisoformat(doc["updated"]))
    expected = daily_history(names, results)
    if serialize(doc) != serialize(rebuilt) or serialize(history) != serialize(expected):
        raise ValueError("Inconsistent publication artifact")
    if destination is not None:
        current = destination / "popularity.json"
        if current.exists() and check(current)["updated"] >= rebuilt["updated"]:
            return
    publish(root if destination is None else destination, rebuilt, expected)


def daily_history(names, results):
    return {m.name_with_owner: dict(nodeId=m.node_id, **counters(m))
            for m in group(names, results).values()}


def refresh(root, request, clock, dry_run, summary=None):
    start = time.monotonic()
    sources = inventory(root)
    counts = sum((counts for counts, _ in sources.values()), Counter())
    names = sorted(counts)
    path = root / "popularity.json"
    previous = check(path) if path.exists() else None
    client = Client(request)
    results = fetch_batch(names, client)
    now = clock().astimezone(UTC).replace(microsecond=0)
    cache = root / ".cache/popularity"
    report = {"cost": client.cost, "sources": {}}
    for src, (keys, skipped) in sources.items():
        fresh = sum(isinstance(results[k], Measurement) for k in keys)
        report["sources"][src] = dict(
            fresh=fresh, total=len(keys), skipped=skipped,
            coveragePercent=round(100 * fresh / len(keys), 2) if keys else None)
    failures = Counter(r.category for r in results.values() if isinstance(r, FetchError))
    report.update(errors=failures, permanent=sum(failures[k] for k in PERMANENT),
                  transient=sum(n for k, n in failures.items() if k not in PERMANENT))
    try:
        if client.stop and any(isinstance(v, FetchError) and v.category == "rate_limit"
                               for v in results.values()):
            raise ValueError(f"Rate limit exhausted, reset {client.stop.resume_at}")
        doc, stats = build_index(names, results, previous, now)
        report.update(stats)
        rows = doc["repositories"]
        for field in ("null", "zero"):
            report[field + "Percent"] = round(100 * report[field] / len(rows), 2)
        report["bytes"] = len(serialize(doc).encode())
        report["top30"] = {k: rows[k] for k in sorted(rows, key=lambda k: (-rows[k]["score"], k))[:30]}
        shared = Counter()
        for key in names:
            shared[doc["aliases"].get(key, key)] += counts[key]
        report["shared"] = {key: n for key, n in shared.items() if n > 1}
        if dry_run:
            atomic_write(cache / "popularity.json", serialize(doc))
        else:
            history = daily_history(names, results)
            bundle = cache / "bundle"
            errors = {k: v.category for k, v in results.items() if isinstance(v, FetchError)}
            atomic_write(bundle / "errors.json", serialize(errors))
            atomic_write(bundle / "history.json", serialize(history))
            atomic_write(bundle / "popularity.json", serialize(doc))
            publish(root, doc, history)
    finally:
        report["seconds"] = round(time.monotonic() - start, 2)
        atomic_write(cache / "report.json", json.dumps(report, indent=2) + "\n")
        if summary:
            with open(summary, "a", encoding="utf-8") as stream:
                stream.write("## Popularity\n\n```json\n" + json.dumps(report, indent=2) + "\n```\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--install", type=Path, metavar="BUNDLE")
    parser.add_argument("--publish-to", type=Path, metavar="CHECKOUT",
                        help="Publish a validated bundle to a separate checkout")
    args = parser.parse_args()
    if args.publish_to is not None and args.install is None:
        parser.error("--publish-to requires --install")
    root = Path(".")
    if args.install:
        install(root, args.install, args.publish_to)
    elif args.check:
        check(root / "popularity.json")
    else:
        refresh(root, post, lambda: datetime.now(UTC), args.dry_run, os.getenv("GITHUB_STEP_SUMMARY"))


if __name__ == "__main__":
    main()
