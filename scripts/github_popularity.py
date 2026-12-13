"""Read-only GitHub GraphQL transport and complete repository observations."""

import json
import os
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RATE = "rateLimit { cost remaining resetAt }"
PAGE = "pageInfo { hasNextPage endCursor }"
ASSETS = PAGE + " nodes { id name downloadCount }"
RELEASES = PAGE + " nodes { id isDraft releaseAssets(first:20) { " + ASSETS + " } }"
REPO = "id nameWithOwner isPrivate stargazerCount forkCount releases(first:10) { " + RELEASES + " }"


@dataclass(frozen=True)
class Measurement:
    node_id: str
    name_with_owner: str
    stars: int
    forks: int
    downloads: int | None
    observed_at: str


@dataclass(frozen=True)
class FetchError:
    category: str
    resume_at: str | None = None


def timestamp():
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def post(query, variables):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN for collection")
    req = Request("https://api.github.com/graphql",
                  json.dumps({"query": query, "variables": variables}).encode(),
                  {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urlopen(req, timeout=45) as response:
        payload = json.load(response)
        if response.headers.get("X-RateLimit-Remaining") == "0":
            payload["_exhausted"] = True
        return payload


def retry_after(value):
    if not value:
        return 0
    if value.isdigit():
        return int(value)
    return (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds()


def valid_id(node):
    return isinstance(node["id"], str) and bool(node["id"])


def valid_counter(value):
    return type(value) is int and 0 <= value < 2**63


class Client:
    def __init__(self, request):
        self.request = request
        self.cost = 0
        self.stop = None

    def execute(self, query, variables):
        for delay in (2, 8, None):
            if self.stop:
                return self.stop
            try:
                payload = self.request(query, variables)
                rate = (payload.get("data") or {}).get("rateLimit") or {}
                self.cost += rate.get("cost", 0)
                if (payload.get("_exhausted") or rate.get("remaining") == 0
                        or any(e.get("type") == "RATE_LIMITED" for e in payload.get("errors", []))):
                    self.stop = FetchError("rate_limit", rate.get("resetAt"))
                return payload
            except HTTPError as exc:
                headers = exc.headers or {}
                if headers.get("X-RateLimit-Remaining") == "0" or exc.code == 403:
                    self.stop = FetchError("rate_limit", headers.get("X-RateLimit-Reset"))
                    return self.stop
                if exc.code != 429 and not 500 <= exc.code < 600:
                    return FetchError("http")
                if delay is None:
                    if exc.code == 429:
                        self.stop = FetchError("rate_limit")
                    return self.stop or FetchError("http")
                delay = max(delay, retry_after(headers.get("Retry-After")))
            except (TimeoutError, URLError, ConnectionError):
                if delay is None:
                    return FetchError("network")
            except ValueError:
                return FetchError("response")
            time.sleep(delay)

    def nodes(self, parent, field):
        if field == "releases":
            kind, size, selection = "Repository", 10, RELEASES
        else:
            kind, size, selection = "Release", 20, ASSETS
        page = parent[field]
        seen = set()
        while True:
            if not isinstance(page["nodes"], list):
                raise ValueError
            yield from page["nodes"]
            info = page["pageInfo"]
            if info["hasNextPage"] is False:
                return
            cursor = info["endCursor"]
            if info["hasNextPage"] is not True or not cursor or cursor in seen:
                raise ValueError
            seen.add(cursor)
            query = (f"query($id:ID!,$after:String!) {{ {RATE} node(id:$id) {{ ... on {kind} {{ "
                     f"{field}(first:{size},after:$after) {{ {selection} }} }} }} }}")
            result = self.execute(query, {"id": parent["id"], "after": cursor})
            if isinstance(result, FetchError) or result.get("errors"):
                raise ValueError
            page = result["data"]["node"][field]

    def measure(self, repo):
        if repo["isPrivate"] is True:
            return FetchError("private")
        if repo["isPrivate"] is not False or not valid_id(repo):
            raise ValueError
        if not all(valid_counter(repo[k]) for k in ("stargazerCount", "forkCount")):
            raise ValueError
        assets = {}
        for release in self.nodes(repo, "releases"):
            if release["isDraft"] is True:
                continue
            if release["isDraft"] is not False or not valid_id(release):
                raise ValueError
            for asset in self.nodes(release, "releaseAssets"):
                count = asset["downloadCount"]
                if not valid_id(asset) or not valid_counter(count):
                    raise ValueError
                if asset["name"].lower().endswith(".fwsc"):
                    assets[asset["id"]] = count
        return Measurement(repo["id"], repo["nameWithOwner"].lower(), repo["stargazerCount"],
                           repo["forkCount"], sum(assets.values()) if assets else None, timestamp())

    def batch(self, names):
        if self.stop:
            return dict.fromkeys(names, self.stop)
        variables, fields = {}, {}
        for i, name in enumerate(names):
            variables[f"o{i}"], variables[f"n{i}"] = name.split("/")
            fields[f"r{i}"] = f"r{i}:repository(owner:$o{i},name:$n{i}) {{ {REPO} }}"
        args = ",".join(f"${key}:String!" for key in variables)
        result = self.execute(f"query({args}) {{ {RATE} {' '.join(fields.values())} }}", variables)
        if isinstance(result, FetchError):
            return dict.fromkeys(names, result)
        failed = {}
        for error in result.get("errors", []):
            path = error.get("path")
            if not path or path[0] not in fields:
                return dict.fromkeys(names, self.stop or FetchError("graphql"))
            missing = len(path) == 1 and error.get("type") == "NOT_FOUND"
            failed[path[0]] = self.stop or FetchError("missing" if missing else "graphql")
        output = {}
        for alias, name in zip(fields, names):
            try:
                output[name] = failed.get(alias) or self.measure(result["data"][alias])
            except (TypeError, KeyError, AttributeError, ValueError):
                output[name] = self.stop or FetchError("incomplete")
        return output


def fetch_batch(names: list[str], request: Callable) -> dict[str, Measurement | FetchError]:
    client = request if isinstance(request, Client) else Client(request)
    results = {}
    for start in range(0, len(names), 20):
        results.update(client.batch(names[start:start + 20]))
    return results
