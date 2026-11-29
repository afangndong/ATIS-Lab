#!/usr/bin/env python3
"""Erzeugt .env mit Zufallspasswoertern und das SSH-Schluesselpaar fuer das Lab."""

import os
import secrets
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    env = ROOT / ".env"
    if env.exists():
        print(".env existiert bereits, bleibt unveraendert.")
    else:
        lines = []
        for line in (ROOT / ".env.example").read_text().splitlines():
            if line.endswith("=CHANGE_ME"):
                line = line.replace("CHANGE_ME", secrets.token_hex(12))
            lines.append(line)
        env.write_text("\n".join(lines) + "\n")
        print(".env erzeugt.")

    key = ROOT / "secrets" / "deploy_key"
    key.parent.mkdir(exist_ok=True)
    if key.exists():
        print("SSH-Schluessel existiert bereits.")
    else:
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "lab-deploy", "-f", str(key)],
            check=True,
        )
        print("SSH-Schluessel erzeugt.")
    # Nur Lab: der Jenkins-Benutzer im Container muss die Datei lesen koennen.
    os.chmod(key, 0o644)


if __name__ == "__main__":
    main()
