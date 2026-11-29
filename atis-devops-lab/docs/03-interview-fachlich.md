# Fachliche und persönliche Fragen

Termin laut deinem Stand: **Mo, 07.12.2026, 14:00, Video, Matthias Bender (Teamleiter Delivery)**.

## Die Firma
ATIS systems aus Bad Homburg arbeitet laut öffentlichen Firmenverzeichnissen an Systemen zur
Sprachaufzeichnung und Telekommunikationsüberwachung für Netzbetreiber und Sicherheitsbehörden,
außerdem werden IT-Forensik und Datenanalyse genannt. Prüfe das auf der Firmenwebsite.

Meine Annahmen daraus (im Gespräch erfragen, nicht behaupten): Kundenumgebungen können
abgeschottet sein; Nachvollziehbarkeit, Zugriffsschutz und Dokumentation sind besonders wichtig;
eine Sicherheitsüberprüfung kann verlangt werden. Überlege vorher, wie du zu diesem Umfeld stehst.

## Aufgaben der Stelle -> dein Beleg
| Aufgabe | Aus deinem Werdegang | Aus dem Lab |
|---|---|---|
| Build & Delivery | Schüco: Jenkins-Pipelines | Jenkinsfile |
| Artefakt-Repositories | [eigene Erfahrung ehrlich benennen] | Nexus, Rechte, Cleanup |
| Kundensysteme | Hörmann: IT-Support / Anwendungsbetrieb | provision/deploy |
| Optimierung | [ein konkretes Beispiel] | Übung 8 |
| Automatisierung | Schüco: Ansible, Prometheus/Grafana | Rollen, Skripte |
| Teamwork | [Beispiel mit Entwicklung/Fachbereich] | |
| Standardisierung & Sicherheit | [Beispiel] | JCasC, Least Privilege, Doku |

Sag klar, was produktive Erfahrung war und was Lab ist. Beispiel:
"Nexus habe ich mir in einem eigenen Lab erarbeitet: Repositories, Rollen, Aufbewahrung."
Nur sagen, nachdem du es selbst gestartet und verstanden hast.

## Selbstvorstellung (ca. 90 Sekunden, anpassen)
"Ich bin IT-Fachmann mit B.Sc. Informatik aus Paderborn und studiere nebenbei im Master an der
FernUniversität Hagen. Bei Schüco war ich von 2021 bis Anfang 2025 im DevOps-Umfeld, zuerst als
Werkstudent, dann als DevOps Engineer, mit Jenkins, Docker, Kubernetes, Ansible und Monitoring.
Seit März 2025 arbeite ich bei Hörmann in der Abteilung Informatik an Anwendungen und
Schnittstellen. Ich möchte wieder voll in Build, Delivery und Automatisierung arbeiten - genau
das beschreibt Ihre Stelle."

## STAR-Geschichten (Situation, Aufgabe, Aktion, Resultat) - mit echten Details füllen
1. Pipeline gebaut oder verbessert (Schüco)
   S: [ ]  A: [ ]  Meine Aktion: [ ]  Ergebnis mit Zahl, falls belegbar: [ ]
2. Störung gefunden und behoben
3. Wiederkehrende Aufgabe automatisiert
4. Anwender oder Kunde mit dringendem Problem (Hörmann)
5. Eigener Fehler und was du geändert hast
6. Uneinigkeit im Team

## Typische Fragen und Antwortkern
- **Warum ATIS?** Aufgabe (ganze Kette bis zum Kundensystem), Verantwortung, ein konkreter Punkt
  von der Website.
- **Warum Wechsel nach kurzer Zeit?** Positiv und kurz: Schwerpunkt DevOps. Nichts Negatives
  über Arbeitgeber.
- **Stärken / Entwicklungsfeld?** Je mit Beispiel und Maßnahme.
- **Neue Technologie lernen?** Doku, kleines Lab, Fehler provozieren, dokumentieren.
- **Kunde meldet: nach dem Update geht nichts.** Auswirkung klären, informieren, Rollback
  anbieten, Logs und Versionen sichern, Ursache, Nachbereitung.
- **Freitagnachmittag-Release?** Risiko, Freigabe, Rollback, Erreichbarkeit; sonst verschieben.
- **Entwickler will Tests überspringen.** Zuhören, Risiko benennen, Alternative anbieten,
  Entscheidung transparent mit Verantwortlichen treffen.
- **Dokumentation?** Beim Code, kurz, mit Runbook für Deployment und Rollback.
- **Start und Umzug?** Wie schon an die Personalabteilung geschrieben: 3 Monate Frist, Februar
  realistisch (früher möglich), umzugsbereit, hybrid bis 50 %.

## Gute Rückfragen an Herrn Bender
1. Wie sieht der Weg vom Commit bis zum Kundensystem heute aus, und wo hakt er?
2. Welche Artefakt-Repositories und Formate sind im Einsatz?
3. Sind Kundensysteme online erreichbar, oder wird offline bzw. vor Ort ausgeliefert?
4. Wie verteilt sich die Arbeit zwischen Jenkins, GitLab und Ansible?
5. Gibt es Reisen, Rufbereitschaft oder eine Sicherheitsüberprüfung?
6. Was soll nach sechs Monaten erreicht sein?

## Demo (falls gewünscht, 5 Minuten)
Architektur zeigen, Commit, Pipeline, Nexus-Artefakt, Rollback. Als Vorbereitungsprojekt vorstellen
und offen sagen, dass du es mit KI-Unterstützung aufgebaut hast - dann jede Zeile erklären können.
