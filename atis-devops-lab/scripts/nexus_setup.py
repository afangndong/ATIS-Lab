#!/usr/bin/env python3
"""Richtet Nexus per REST-API ein (idempotent): Passwort, Repos, Rollen, Benutzer."""

import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from nexus_client import Nexus, NexusError

ROOT = Path(__file__).resolve().parent.parent
REPOS = {
    "app-releases": (
        "raw/hosted",
        {
            "storage": {
                "blobStoreName": "default",
                "strictContentTypeValidation": False,
                "writePolicy": "ALLOW_ONCE",
            },
            "raw": {"contentDisposition": "ATTACHMENT"},
        },
    ),
    "pypi-proxy": (
        "pypi/proxy",
        {
            "storage": {"blobStoreName": "default", "strictContentTypeValidation": True},
            "proxy": {
                "remoteUrl": "https://pypi.org",
                "contentMaxAge": 1440,
                "metadataMaxAge": 1440,
            },
            "negativeCache": {"enabled": True, "timeToLive": 1440},
            "httpClient": {"blocked": False, "autoBlock": True},
        },
    ),
}


def view(fmt, repo, *actions):
    return [f"nx-repository-view-{fmt}-{repo}-{action}" for action in actions]


ROLES = {
    "ci-publisher": view("raw", "app-releases", "browse", "read", "add", "edit")
    + view("pypi", "pypi-proxy", "browse", "read"),
    "deploy-reader": view("raw", "app-releases", "browse", "read"),
}


def load_env(path):
    if not path.exists():
        sys.exit(".env fehlt. Erst 'make setup' ausfuehren.")
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def wait_for(url, seconds=600):
    print("Warte auf Nexus (erster Start dauert einige Minuten) ...")
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/service/rest/v1/status/writable", timeout=5):
                return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(5)
    sys.exit("Nexus nicht erreichbar. Pruefe: docker compose logs nexus")


def login_as_admin(url, password):
    admin = Nexus(url, "admin", password)
    try:
        admin.request("GET", "/service/rest/v1/repositories")
        return admin
    except NexusError as err:
        if err.status != 401:
            raise
    # Erststart: Standardpasswort ersetzen.
    initial = Nexus(url, "admin", "admin123")
    initial.request(
        "PUT",
        "/service/rest/v1/security/users/admin/change-password",
        password,
        "text/plain",
    )
    print("Admin-Passwort gesetzt.")
    return admin


def handle_eula(admin):
    try:
        eula = admin.request("GET", "/service/rest/v1/system/eula")
    except NexusError as err:
        if err.status == 404:  # aeltere Versionen haben keine EULA-Schnittstelle
            return
        raise
    if eula.get("accepted"):
        return
    if os.environ.get("ACCEPT_NEXUS_EULA") != "yes":
        sys.exit(
            "Die Nexus-Community-Edition-Lizenz ist noch nicht akzeptiert.\n"
            "Lies sie (http://localhost:8081, Anmeldung als admin). Wenn du zustimmst,\n"
            "setze ACCEPT_NEXUS_EULA=yes in .env und starte 'make nexus-setup' erneut."
        )
    admin.request("POST", "/service/rest/v1/system/eula", {**eula, "accepted": True})
    print("EULA akzeptiert.")


def ensure_repos(admin):
    existing = {r["name"] for r in admin.request("GET", "/service/rest/v1/repositories")}
    for name, (kind, config) in REPOS.items():
        if name in existing:
            print(f"Repository vorhanden: {name}")
            continue
        body = {"name": name, "online": True, **config}
        admin.request("POST", f"/service/rest/v1/repositories/{kind}", body)
        print(f"Repository angelegt: {name}")


def ensure_role(admin, role, privileges):
    body = {"id": role, "name": role, "description": role, "privileges": privileges, "roles": []}
    try:
        admin.request("POST", "/service/rest/v1/security/roles", body)
        print(f"Rolle angelegt: {role}")
    except NexusError as err:
        if err.status != 400:
            raise
        admin.request("PUT", f"/service/rest/v1/security/roles/{role}", body)
        print(f"Rolle aktualisiert: {role}")


def ensure_user(admin, user, password, role):
    found = admin.request("GET", f"/service/rest/v1/security/users?userId={user}")
    if any(u["userId"] == user for u in found):
        admin.request(
            "PUT",
            f"/service/rest/v1/security/users/{user}/change-password",
            password,
            "text/plain",
        )
        print(f"Passwort aktualisiert: {user}")
        return
    admin.request(
        "POST",
        "/service/rest/v1/security/users",
        {
            "userId": user,
            "firstName": user,
            "lastName": "lab",
            "emailAddress": f"{user}@example.invalid",
            "password": password,
            "status": "active",
            "roles": [role],
        },
    )
    print(f"Benutzer angelegt: {user}")


def main():
    load_env(ROOT / ".env")
    url = os.environ.get("NEXUS_HOST_URL", "http://localhost:8081")
    wait_for(url)
    admin = login_as_admin(url, os.environ["NEXUS_ADMIN_PASSWORD"])
    handle_eula(admin)
    ensure_repos(admin)
    for role, privileges in ROLES.items():
        ensure_role(admin, role, privileges)
    ensure_user(admin, "ci", os.environ["NEXUS_CI_PASSWORD"], "ci-publisher")
    ensure_user(admin, "reader", os.environ["NEXUS_READER_PASSWORD"], "deploy-reader")
    print("Nexus ist eingerichtet.")


if __name__ == "__main__":
    main()
