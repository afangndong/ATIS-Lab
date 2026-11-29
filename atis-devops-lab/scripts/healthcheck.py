#!/usr/bin/env python3
"""Monitoring/Smoke-Test: prueft Health-Endpunkte. Exit 0 = ok, 2 = Fehler."""

import argparse
import json
import sys
import time
import urllib.request


def check(url, expect_version=None, timeout=5):
    result = {"url": url, "ok": False}
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.load(resp)
        result["version"] = data.get("version")
        if data.get("status") != "ok":
            result["error"] = f"status={data.get('status')}"
        elif expect_version and data.get("version") != expect_version:
            result["error"] = f"erwartet {expect_version}"
        else:
            result["ok"] = True
    except (OSError, ValueError) as err:
        result["error"] = str(err)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--expect-version")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--delay", type=float, default=2)
    args = parser.parse_args()

    failed = False
    for url in args.urls:
        for attempt in range(1, args.retries + 1):
            result = check(url, args.expect_version)
            if result["ok"] or attempt == args.retries:
                break
            time.sleep(args.delay)
        print(json.dumps(result))
        failed = failed or not result["ok"]
    sys.exit(2 if failed else 0)


if __name__ == "__main__":
    main()
