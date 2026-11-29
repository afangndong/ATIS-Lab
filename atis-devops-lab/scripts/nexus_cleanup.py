#!/usr/bin/env python3
"""Aufbewahrungsregel: die neuesten N Releases behalten. Standard ist Dry-Run."""

import argparse
import re

from nexus_client import from_env

PATTERN = re.compile(r"atis-demo/(\d+(?:\.\d+){3})/")


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def select_obsolete(versions, keep, protected=()):
    """Liefert die zu loeschenden Versionen, aelteste zuerst."""
    if keep < 1:
        raise ValueError("keep muss mindestens 1 sein")
    ordered = sorted(set(versions), key=version_key)
    return [v for v in ordered[:-keep] if v not in set(protected)]


def list_components(nexus, repo):
    token = None
    while True:
        path = f"/service/rest/v1/components?repository={repo}"
        if token:
            path += f"&continuationToken={token}"
        page = nexus.request("GET", path)
        yield from page["items"]
        token = page.get("continuationToken")
        if not token:
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default="app-releases")
    parser.add_argument("--keep", type=int, default=5)
    parser.add_argument(
        "--protect", action="append", default=[], help="Version, die beim Kunden laeuft"
    )
    parser.add_argument("--delete", action="store_true", help="wirklich loeschen")
    args = parser.parse_args()

    nexus = from_env()
    by_version = {}
    for item in list_components(nexus, args.repo):
        match = PATTERN.search(item["name"].lstrip("/"))
        if match:
            by_version.setdefault(match.group(1), []).append(item["id"])

    obsolete = select_obsolete(by_version, args.keep, args.protect)
    if not obsolete:
        print("Nichts zu loeschen.")
    for version in obsolete:
        if args.delete:
            for component_id in by_version[version]:
                nexus.request("DELETE", f"/service/rest/v1/components/{component_id}")
            print(f"Geloescht: {version}")
        else:
            print(f"Wuerde loeschen: {version} (Dry-Run)")


if __name__ == "__main__":
    main()
