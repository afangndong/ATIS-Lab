#!/usr/bin/env python3
"""Baut ein Offline-Release-Bundle: Wheels + Manifest + SHA-256-Pruefsumme."""

import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "src" / "atis_demo" / "_version.py"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_commit():
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return result.stdout.strip() or "unbekannt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-number", default="0")
    parser.add_argument("--build-url", default="lokal")
    parser.add_argument("--out", default=str(ROOT / "dist"))
    args = parser.parse_args()

    base = (ROOT / "VERSION").read_text().strip()
    version = f"{base}.{args.build_number}"
    if not re.fullmatch(r"\d+(\.\d+){3}", version):
        sys.exit(f"Ungueltige Version: {version}")

    out = Path(args.out).resolve()
    name = f"atis-demo-{version}"
    stage = out / name
    shutil.rmtree(stage, ignore_errors=True)
    # Reste alter Builds entfernen, sonst koennen alte Dateien im Wheel landen.
    shutil.rmtree(ROOT / "build", ignore_errors=True)
    wheelhouse = stage / "wheelhouse"
    wheelhouse.mkdir(parents=True)

    original = VERSION_FILE.read_text()
    try:
        VERSION_FILE.write_text(f'__version__ = "{version}"\n')
        subprocess.run(
            [sys.executable, "-m", "pip", "wheel", "--wheel-dir", str(wheelhouse), str(ROOT)],
            check=True,
        )
    finally:
        VERSION_FILE.write_text(original)

    manifest = {
        "name": "atis-demo",
        "version": version,
        "git_commit": git_commit(),
        "build_url": args.build_url,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "files": {p.name: sha256(p) for p in sorted(wheelhouse.glob("*.whl"))},
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    bundle = out / f"{name}.tar.gz"
    with tarfile.open(bundle, "w:gz") as tar:
        tar.add(stage / "manifest.json", arcname="manifest.json")
        tar.add(wheelhouse, arcname="wheelhouse")
    (out / f"{name}.tar.gz.sha256").write_text(sha256(bundle) + "\n")
    (out / "version.txt").write_text(version + "\n")
    print(f"Release gebaut: {bundle}")


if __name__ == "__main__":
    main()
