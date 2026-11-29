"""Kleiner Nexus-REST-Client, nur Standardbibliothek."""

import base64
import json
import os
import urllib.error
import urllib.request


class NexusError(RuntimeError):
    def __init__(self, status, message):
        super().__init__(f"Nexus HTTP {status}: {message}")
        self.status = status


class Nexus:
    def __init__(self, url, user, password, timeout=60):
        self.url = url.rstrip("/")
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.auth = f"Basic {token}"
        self.timeout = timeout

    def request(self, method, path, body=None, content_type="application/json"):
        data = body
        if body is not None and not isinstance(body, (bytes, str)):
            data = json.dumps(body)
        if isinstance(data, str):
            data = data.encode()
        req = urllib.request.Request(self.url + path, data=data, method=method)
        req.add_header("Authorization", self.auth)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", content_type)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read()
                is_json = "json" in resp.headers.get("Content-Type", "")
                return json.loads(raw) if raw and is_json else raw
        except urllib.error.HTTPError as err:
            raise NexusError(err.code, err.read().decode(errors="replace")[:500]) from err

    def exists(self, path):
        try:
            self.request("HEAD", path)
            return True
        except NexusError as err:
            if err.status == 404:
                return False
            raise


def from_env():
    missing = [k for k in ("NEXUS_URL", "NEXUS_USER", "NEXUS_PASSWORD") if not os.environ.get(k)]
    if missing:
        raise SystemExit(f"Fehlende Umgebungsvariablen: {', '.join(missing)}")
    return Nexus(os.environ["NEXUS_URL"], os.environ["NEXUS_USER"], os.environ["NEXUS_PASSWORD"])
