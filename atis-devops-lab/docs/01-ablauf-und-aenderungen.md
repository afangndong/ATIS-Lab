# Wie alles zusammenspielt und wie Änderungen laufen

```mermaid
flowchart LR
  Dev[Entwickler] -->|commit / PR| Git[GitHub]
  Git -->|Polling oder Webhook| J[Jenkins]
  J -->|pip| P[(Nexus pypi-proxy)]
  J -->|Bundle + SHA-256| R[(Nexus app-releases)]
  J -->|Ansible per SSH| T[Kunde TEST]
  R -->|Download| T
  J -->|Freigabe, dann Ansible| K[Kunde PROD]
  R -->|dasselbe Bundle| K
```

## Der Weg einer Änderung
| Schritt | Was passiert | Wo bei Fehler schauen |
|---|---|---|
| 1 Branch + Commit | `git switch -c feature/ping` | lokal `make test` |
| 2 Pull Request | GitHub Actions: Lint, Tests, Build; Review | Actions-Log |
| 3 Merge nach `main` | Jenkins bemerkt den Commit | Polling-Log |
| 4 Lint und Tests | Abbruch beim ersten Fehler | JUnit-Report |
| 5 Release bauen | Version `1.0.0.<Build>`, Manifest, Prüfsumme | `dist/` |
| 6 Nexus | Upload, nie überschreiben | HTTP 401/403 = Rechte, 400 = Repo-Regel |
| 7 Deploy TEST | Download, Prüfsumme, venv, Symlink, Neustart, Health | Ansible-Log |
| 8 Smoke-Test | Version stimmt? | `healthcheck.py` |
| 9 Freigabe | Mensch entscheidet | |
| 10 Deploy PROD | **dasselbe Artefakt** wie in TEST | |

Grundsatz: **Build once, deploy many.** Zwischen TEST und PROD ändert sich nur die Konfiguration
(Inventory, group_vars), nie das Artefakt.

## Auf dem Kundensystem
    /opt/atis-demo/
      releases/1.0.0.3/   (wheelhouse, venv, manifest.json, app.env)
      releases/1.0.0.4/
      current -> releases/1.0.0.4
      downloads/  bin/appctl  shared/app.log

Rollback = Symlink zurück + Neustart. Er funktioniert ohne Neubau und ohne Internet.
Grenze: Datenbankänderungen rollt ein Symlink nicht zurück (dafür abwärtskompatible Migrationen
und Backup).

## Übungen (in dieser Reihenfolge)

### Ü1 Neues Feature
In `src/atis_demo/app.py` ergänzen:

    @app.get("/api/ping")
    def ping():
        return {"pong": True}

Test in `tests/test_app.py`:

    def test_ping():
        assert json.loads(get("/api/ping")["body"]) == {"pong": True}

Dann Branch, Commit, Merge, Pipeline beobachten, `curl localhost:8001/api/ping`.

### Ü2 Kaputter Test
Ändere `{"pong": True}` im Test auf `False`. Erwartung: Pipeline rot bei "Lint und Tests",
nichts landet in Nexus.

### Ü3 Kaputtes Release
Neuer Build mit `SIMULATE_FAILURE=true`. Erwartung: Deploy TEST scheitert, Ansible rollt auf das
vorherige Release zurück, `localhost:8001/health` zeigt die alte Version. Voraussetzung: es gab
schon ein erfolgreiches Deployment. Das kaputt konfigurierte Artefakt liegt trotzdem in Nexus -
überlege, wie man es markieren würde (Promotion in ein "freigegeben"-Repo).

### Ü4 Manueller Rollback
`DEPLOY_VERSION=1.0.0.<alt>` setzen. Es wird nicht gebaut, nur ausgerollt.

### Ü5 Konfiguration ändern
`app_port` für PROD wäre eine Änderung in `group_vars` (dann auch Compose und Smoke-Test).
Einfacher: `keep_releases` in `prod.yml` ändern, committen, ausrollen.

### Ü6 Idempotenz zeigen
Gleiche Version zweimal ausrollen: zweiter Lauf `changed=0`, kein Neustart.

### Ü7 Repository-Pflege
`make cleanup-dry`. Löschen nur mit `--delete`; laufende Kundenversionen mit `--protect` schützen.
Danach in Nexus den Task zum Komprimieren des Blob Stores ansehen.

### Ü8 Eigene Optimierungsideen (je eine umsetzen)
- Shared Library für `deploy()` und `withNexusPip()`
- eigener Jenkins-Agent statt Controller-Builds
- Abhängigkeiten mit Hashes pinnen, SBOM und Schwachstellenscan als Stage
- Artefakte signieren
- Prometheus + Grafana auf `/metrics`
- ansible-lint als Stage (meldet derzeit nur fehlende Variablen-Präfixe in der Rolle)

## Zwei echte Fehler aus meinem Testlauf (gut zum Erzählen, aber als Lab-Beispiel kennzeichnen)
1. **Rollback wirkungslos:** Die Konfiguration lag gemeinsam für alle Releases, und `-e` hat in
   Ansible die höchste Priorität. Die Rettung schrieb den Fehler erneut. Lösung: Konfiguration je
   Release ablegen.
2. **Typfehler im Monitoring:** Werte aus `-e key=value` sind Strings. Lösung: `| int`.
