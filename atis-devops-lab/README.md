# ATIS-DevOps-Lab: von Git bis zum Kundensystem

Python-App -> Git/GitHub -> Jenkins -> Nexus -> Ansible -> Kundensystem TEST -> Freigabe -> PROD

| Ordner / Datei | Aufgabe | Bezug zur Stelle |
|---|---|---|
| `src/`, `tests/` | kleine Web-App mit `/health` und `/metrics` | Zusammenarbeit mit Entwicklung |
| `Jenkinsfile` | Build- und Delivery-Pipeline | Build & Delivery |
| `jenkins/` | Jenkins-Image, Plugin-Liste, JCasC | Standardisierung |
| `scripts/` | Python: Build, Publish, Setup, Cleanup, Healthcheck | Automatisierung, Artefakt-Repos |
| `ansible/` | Provisionierung, Deployment mit Rollback, Monitoring | Kundensysteme, Automatisierung |
| `customer/` | simulierte Kundenserver (SSH) | Kundensysteme |
| `.github/`, `.gitlab-ci.yml` | CI-Varianten zum Vergleich | Tool-Breite |
| `deploy/k8s/` | Beispiel-Manifest (Zusatz, nicht in der Pipeline) | Erklärübung |
| `docs/` | Ablauf, Interviewfragen, Spickzettel, Lernplan | Vorbereitung |

## Teststand (ehrlich)

| Geprüft | Wie |
|---|---|
| Unit-Tests, Ruff, Release-Build | ausgeführt |
| Publish, Cleanup | gegen einen kleinen Nexus-Nachbau |
| Deploy, Idempotenz, automatischer und manueller Rollback, Monitoring | Ansible lokal (connection=local) gegen den Nachbau |
| Jenkinsfile | Groovy-Linter, 0 Fehler (1 gewollte Warnung) |
| `docker-compose.yml` | `docker compose config` |
| **Nicht geprüft** | Start der Container (Jenkins, Nexus, Kundensysteme), JCasC, Plugins, `nexus_setup.py` gegen echtes Nexus, SSH-Weg, `provision.yml`, GitHub Actions, GitLab CI, K8s-Manifest |

Beim ersten echten Start können also noch Fehler auftauchen. Das ist gutes Interview-Material:
notiere Symptom, Ursache und Lösung.

## Voraussetzungen
- Linux (z.B. Kali), macOS oder Windows mit WSL2
- Docker mit Compose-Plugin, Git, Python 3.10+ mit venv, make, ssh-keygen
- Empfehlung: 8 GB RAM frei für Docker (mein Richtwert), ca. 10 GB Platte
- Internet für den ersten Image-, Plugin- und Paket-Download

## Start in Etappen

### Etappe 1: App verstehen (ohne Docker)
    git init -b main && git add -A && git commit -m "Initialer Stand"
    make test
    make build          # Ergebnis: dist/atis-demo-1.0.0.0.tar.gz

### Etappe 2: Lab starten
    make setup          # .env und SSH-Schlüssel (secrets/)
    make up
    make ps

### Etappe 3: Nexus
    make nexus-setup

Beim ersten Mal stoppt das Skript wegen der Lizenz. Öffne http://localhost:8081, melde dich als
`admin` an (Passwort: `NEXUS_ADMIN_PASSWORD` aus `.env`), lies die Community-Edition-Lizenz.
Wenn du zustimmst: `ACCEPT_NEXUS_EULA=yes` in `.env`, dann erneut `make nexus-setup`.

Kontrolle: Repositories `app-releases` (raw, "Disable redeploy") und `pypi-proxy`;
Benutzer `ci` (schreiben) und `reader` (nur lesen).

### Etappe 4: Kundensysteme provisionieren
    make provision

### Etappe 5: Pipeline
1. http://localhost:8080, Benutzer `admin`, Passwort `JENKINS_ADMIN_PASSWORD` aus `.env`.
2. Job `atis-demo` -> **Build Now** (der erste Lauf registriert Parameter und Polling).
3. Danach http://localhost:8001/health (TEST) prüfen.
4. **Build with Parameters** -> `DEPLOY_PROD` -> Freigabe klicken -> http://localhost:8002/health.
5. `make monitor`

### Etappe 6: GitHub
Leeres **privates** Repo auf GitHub anlegen, dann:

    git remote add origin https://github.com/<dein-user>/atis-devops-lab.git
    git push -u origin main

Jenkins umstellen: in `.env` `GIT_REPO_URL=https://github.com/<dein-user>/atis-devops-lab.git`,
dann `docker compose up -d jenkins`. Bei einem privaten Repo zusätzlich in Jenkins ein Credential
(Fine-grained Token, nur Lesen auf dieses Repo) anlegen und im Job auswählen. Für dauerhaft:
`credentialsId('github-read')` in `jenkins/jenkins.yaml` im `remote`-Block ergänzen.
`.env` und `secrets/` stehen in `.gitignore` - vor dem Push mit `git status` kontrollieren.

## Fehlersuche
| Symptom | Prüfen |
|---|---|
| Container startet nicht | `docker compose logs <dienst>` |
| Nexus bleibt lange "nicht erreichbar" | RAM; der erste Start dauert mehrere Minuten |
| Jenkins-Build des Images scheitert bei Plugins | Netz/Proxy; `make up` wiederholen |
| Job sieht Änderungen nicht | Committet? Branch `main`? Bis zu 2 Minuten Polling |
| SSH "Permission denied" | `secrets/` vorhanden? `docker compose up -d --force-recreate kunde-test kunde-prod` |
| Rechtefehler bei `secrets/deploy_key` | `make setup` erneut (setzt Leserechte) |
| pip findet keine Pakete | Build mit `USE_NEXUS_PYPI=false` zum Eingrenzen |
| App auf Kundensystem tot | `docker compose exec kunde-test tail -50 /opt/atis-demo/shared/app.log` |

## Nur Lab, produktiv anders
Builds auf dem Controller, HTTP statt TLS, abgeschaltete SSH-Host-Key-Prüfung, lesbarer
Schlüssel, `sudo NOPASSWD:ALL`, Image-Tags ohne feste Version, Passwörter in `.env`.
Diese Liste solltest du im Gespräch selbst nennen und die Alternative erklären können.
