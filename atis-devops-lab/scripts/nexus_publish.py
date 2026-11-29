#!/usr/bin/env python3
"""Laedt Bundle und Pruefsumme in ein Nexus-Raw-Repository (unveraenderlich)."""

import argparse
import sys
from pathlib import Path

from nexus_client import from_env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--dist", default="dist")
    parser.add_argument("--repo", default="app-releases")
    args = parser.parse_args()

    nexus = from_env()
    name = f"atis-demo-{args.version}.tar.gz"
    base = f"/repository/{args.repo}/atis-demo/{args.version}"
    if nexus.exists(f"{base}/{name}"):
        sys.exit(f"{name} existiert bereits. Releases werden nie ueberschrieben.")

    # Pruefsumme zuletzt: liegt sie vor, ist das Release vollstaendig.
    for filename in (name, f"{name}.sha256"):
        data = (Path(args.dist) / filename).read_bytes()
        nexus.request("PUT", f"{base}/{filename}", data, "application/octet-stream")
        print(f"Hochgeladen: {base}/{filename}")


if __name__ == "__main__":
    main()
