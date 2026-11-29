# Welche Sprachen, und was du davon können solltest

| Sprache | Wofür | Priorität |
|---|---|---|
| Bash | `sh`-Schritte, Linux-Alltag | hoch |
| Python | Werkzeuge, APIs, Prüfungen | hoch |
| Groovy (Jenkins-DSL) | Jenkinsfile, Shared Library | hoch |
| YAML + Jinja2 | Ansible, CI-Dateien | hoch |
| Dockerfile / Compose | Umgebungen | mittel |
| SQL, Java/C++-Build-Werkzeuge | je nach Produkt - nachfragen | Bonus |

## Python
    import json, subprocess, sys
    from pathlib import Path

    data = json.loads(Path("dist/atis-demo-1.0.0.1/manifest.json").read_text())
    for name, digest in data["files"].items():
        print(f"{name}: {digest[:12]}")

    result = subprocess.run(["git", "log", "--oneline", "-5"],
                            capture_output=True, text=True, check=True)

    try:
        ...
    except FileNotFoundError as err:
        sys.exit(f"Datei fehlt: {err}")

## Groovy / Jenkinsfile
    pipeline {
        agent any
        parameters { booleanParam(name: 'X', defaultValue: false) }
        stages {
            stage('Build') {
                when { branch 'main' }          // wirkt in Multibranch-Pipelines
                steps {
                    script { def v = readFile('VERSION').trim(); echo "Version ${v}" }
                    sh 'echo "$BUILD_NUMBER"'   // einfache Quotes: Shell setzt ein
                }
            }
            stage('Parallel') {
                parallel {
                    stage('Lint') { steps { sh 'ruff check .' } }
                    stage('Test') { steps { sh 'pytest' } }
                }
            }
        }
        post { always { cleanWs() } }           // braucht Plugin ws-cleanup
    }

Groovy: `"Hallo ${name}"` wird ersetzt, `'...'` nicht. `?.` = sicherer Zugriff,
`?:` = Standardwert, `==~` = Regex trifft komplett.

## Ansible
    - name: Dienst aktiv
      ansible.builtin.systemd_service:
        name: nginx
        state: started
        enabled: true
      become: true

    ansible-playbook -i inv.yml play.yml --check --diff --limit kunde-test -vv

## Bash
    #!/usr/bin/env bash
    set -euo pipefail
    version="${1:?Aufruf: $0 <version>}"
    curl -fsS "http://localhost:8001/health" | grep -q "\"$version\""

## Aufgaben ohne Vorlage lösen
1. Python: alle Versionen aus `dist/` numerisch sortiert ausgeben (1.0.0.10 nach 1.0.0.9).
2. Python: `healthcheck.py` um `--json-file` erweitern, mit Test.
3. Groovy: Lint und Tests parallel ausführen.
4. Ansible: Task, die warnt, wenn weniger als 500 MB frei sind.
5. Bash: die letzten 20 Fehlerzeilen aus `app.log`.
