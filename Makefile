.PHONY: setup up nexus-setup test build monitor provision cleanup-dry logs ps down reset

setup:          ## .env und SSH-Schluessel erzeugen
	python3 scripts/setup_lab.py

up:             ## Lab bauen und starten
	docker compose up -d --build

nexus-setup:    ## Repositories, Rollen, Benutzer anlegen
	python3 scripts/nexus_setup.py

test:           ## Lint und Tests lokal
	python3 -m venv .venv
	.venv/bin/pip install -q -e ".[dev]"
	.venv/bin/ruff check src tests scripts
	.venv/bin/pytest

build: test     ## Release-Bundle lokal bauen
	.venv/bin/python scripts/build_release.py

provision:      ## Kundensysteme provisionieren
	docker compose exec jenkins sh -c 'install -m 600 /run/lab/deploy_key /tmp/lab_key && cd /repo/ansible && ANSIBLE_CONFIG=/repo/ansible/ansible.cfg ansible-playbook -i inventories/lab/hosts.yml playbooks/provision.yml --private-key /tmp/lab_key'

monitor:        ## Zustand der Kundensysteme pruefen
	docker compose exec jenkins sh -c 'install -m 600 /run/lab/deploy_key /tmp/lab_key && cd /repo/ansible && ANSIBLE_CONFIG=/repo/ansible/ansible.cfg ansible-playbook -i inventories/lab/hosts.yml playbooks/monitor.yml --private-key /tmp/lab_key'

cleanup-dry:    ## Zeigt, welche alten Releases geloescht wuerden
	set -a; . ./.env; set +a; NEXUS_URL=http://localhost:8081 NEXUS_USER=admin NEXUS_PASSWORD=$$NEXUS_ADMIN_PASSWORD python3 scripts/nexus_cleanup.py --keep 5

logs:
	docker compose logs -f --tail=100
 
ps:
	docker compose ps

down:           ## Stoppen, Daten bleiben
	docker compose down

reset:          ## ACHTUNG: loescht auch Jenkins- und Nexus-Daten
	docker compose down -v
