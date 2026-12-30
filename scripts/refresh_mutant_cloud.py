#!/usr/bin/env python3
"""Publish a package index using metadata from the Mutant Cloud catalog."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from aggregate_third_party import Fetcher, atomic_write

ORIGIN = "https://mutant.cloud"
UPSTREAM = f"{ORIGIN}/catalog.json"
SHOT_PATH = re.compile(r"/shots/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_.-]+\.(?:png|webp|jpe?g|gif|avif)", re.I)
# These copies inherit the player's author, license and H1 simulator link.
POCKET_PLAYER_BUNDLE = "https://github.com/slowphase/fm1-pocket-player/releases/download/pocket-packages/"
SUPPORTED_PRODUCT = re.compile(r"(?:FM-1|SMK-37 Pro|SMK-37 Elite)_[0-9]{1,16}")
PACKAGE_FIELDS = ("pkg", "product", "size", "sha256")
LISTING_FIELDS = (
    "id", "entry", "name", "author", "repo", "version", "date", "kind", "chip",
    "beta", "lic", "site",
)


def supported_package(row):
    return bool(SUPPORTED_PRODUCT.fullmatch(row["product"])) and 960 <= row["size"] <= 4_194_304


def https_url(value):
    if not isinstance(value, str):
        return False
    url = urlsplit(value)
    return url.scheme == "https" and bool(url.hostname) and url.username is None


def artwork_url(row):
    for field in ("card", "image"):
        value = row.get(field)
        if not isinstance(value, str) or re.search(r"[\s\\#\x00-\x1f\x7f]", value):
            continue
        path, _, query = value.removeprefix(ORIGIN).partition("?")
        if SHOT_PATH.fullmatch(path):
            version = f"?{query}" if re.fullmatch(r"v=[A-Za-z0-9_-]+", query) else ""
            return f"{ORIGIN}{path}{version}"
    return None


def publisher_release(row):
    repo = row.get("repo")
    return bool(repo and row["pkg"].lower().startswith(f"https://github.com/{repo}/releases/download/".lower()))


def unique_packages(rows):
    """Keep the first listing on ties, preferring the declared publisher's release."""
    packages = {}
    for row in rows:
        digest = row["sha256"]
        previous = packages.get(digest)
        if previous and (previous["product"], previous["size"]) != (row["product"], row["size"]):
            raise ValueError(f"Conflicting package metadata for {digest}")
        if not previous or (publisher_release(row) and not publisher_release(previous)):
            packages[digest] = row
    return list(packages.values())


def package_index(data):
    rows = data.get("firmwares")
    updated = data.get("updated")
    if (not isinstance(rows, list) or not 1 <= len(rows) <= 5000 or data.get("count") != len(rows)
            or not isinstance(updated, str) or not updated.strip()):
        raise ValueError("Invalid Mutant Cloud catalog header")

    def package(row):
        if (not isinstance(row, dict) or not https_url(row.get("pkg"))
                or not isinstance(row.get("product"), str) or not row["product"].strip()
                or type(row.get("size")) is not int
                or not isinstance(row.get("sha256"), str) or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"])):
            raise ValueError("Invalid Mutant Cloud package")
        return {key: row[key] for key in PACKAGE_FIELDS}

    ids = set()
    firmwares = []
    for row in rows:
        record = package(row)
        id_, name = row.get("id"), row.get("name")
        if (not isinstance(id_, str) or not 1 <= len(id_) <= 256 or id_ == "mvave-stock" or id_ in ids
                or not isinstance(name, str) or not name.strip()):
            raise ValueError("Invalid or duplicate Mutant Cloud listing")
        ids.add(id_)
        if not supported_package(record) or record["pkg"].lower().startswith(POCKET_PLAYER_BUNDLE):
            continue
        record.update({key: row[key] for key in LISTING_FIELDS if row.get(key) is not None})
        # Flasher rejects encoded separators even in a GitHub release tag.
        if publisher_release(record):
            record["pkg"] = re.sub(
                r"(/releases/download/[a-zA-Z0-9_-]+)%2[Ff](?=[a-zA-Z0-9_-][a-zA-Z0-9_.-]*/[^/]+$)",
                r"\1/", record["pkg"])
        if card := artwork_url(row):
            record["card"] = card
        firmwares.append(record)

    if not firmwares:
        raise ValueError("No compatible FM-1 or SMK-37 packages in Mutant Cloud catalog")
    firmwares = unique_packages(firmwares)
    result = {"updated": updated, "hub": ORIGIN, "upstream": UPSTREAM,
              "count": len(firmwares), "firmwares": firmwares}
    stock = data.get("stock")
    if stock is not None:
        record = package(stock)
        if not https_url(stock.get("source")):
            raise ValueError("Invalid Mutant Cloud stock source")
        if supported_package(record):
            result["stock"] = {**record, "source": stock["source"]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("mutant/catalog.json"))
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/fm1-catalog"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fresh", action="store_true", help="Request a new Mutant Cloud snapshot")
    mode.add_argument("--offline", action="store_true", help="Use the cached catalog")
    args = parser.parse_args()
    response = Fetcher(args.cache_dir, args.offline).get(UPSTREAM, fresh=args.fresh)
    index = package_index(json.loads(response["text"]))
    atomic_write(args.output, json.dumps(index, ensure_ascii=False, indent=2) + "\n")
    print(f"Written: {args.output} ({index['count']} packages)")


if __name__ == "__main__":
    main()
