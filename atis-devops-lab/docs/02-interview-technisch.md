# Technische Fragen mit Kurzantworten

Erst selbst laut antworten, dann vergleichen. Immer möglichst ein eigenes Beispiel anhängen.

## CI/CD und Jenkins
1. **CI, Continuous Delivery, Continuous Deployment?** CI: häufig integrieren, automatisch bauen
   und testen. Delivery: jederzeit auslieferbar, Produktion per Freigabe. Deployment: auch
   Produktion automatisch.
2. **Declarative vs. Scripted Pipeline?** Declarative: feste Struktur (`pipeline { stages }`),
   leichter prüfbar. Scripted: freies Groovy in `node {}`. Mischen über `script {}`.
3. **Was ist ein Jenkinsfile?** Pipeline als Code im Repo: versioniert, reviewbar.
4. **Controller und Agent?** Controller plant und verwaltet, Agents bauen. Produktiv keine Builds
   auf dem Controller (Sicherheit, Last).
5. **Secrets?** Credentials Store + `withCredentials`; einfache Anführungszeichen in `sh`, damit
   Groovy das Geheimnis nicht in den Befehl einsetzt. Maskierung ist kein vollständiger Schutz.
6. **Shared Library?** Wiederverwendbarer Pipeline-Code in eigenem Repo (`vars/`, `src/`),
   Einbindung mit `@Library('name') _`.
7. **Webhook vs. Polling?** Webhook sofort und sparsam; Polling, wenn Jenkins nicht erreichbar ist
   (Lab, abgeschottete Netze).
8. **`when`, `input`, `post`?** Bedingung, manuelle Freigabe, Aktionen nach dem Lauf.
9. **Warum blockiert `input` Ressourcen?** Mit globalem `agent any` bleibt ein Executor belegt.
   Besser `agent none` und Agent je Stage. (Im Lab bewusst einfach - gute Verbesserungsidee.)
10. **Jenkins sichern und warten?** JCasC, Job DSL, Plugin-Liste mit Versionen, Backup von
    `JENKINS_HOME`, LTS-Updates zuerst in Testinstanz.
11. **Pipeline ist rot, was tun?** Erste rote Stage, Log, reproduzieren, letzte Änderung (Code,
    Plugin, Agent, Netz), beheben, Ursache dokumentieren.
12. **Flaky Tests?** Sichtbar machen, isolieren, Ursache beheben; Wiederholen ist nur Notbehelf.

## Artefakt-Repositories (Nexus)
13. **Warum?** Zentrale, unveränderliche Ablage, Nachvollziehbarkeit, Cache externer Pakete,
    Betrieb ohne Internet.
14. **Hosted, Proxy, Group?** Eigene Artefakte; Cache eines externen Repos; eine URL über mehrere.
15. **Release vs. Snapshot?** Release unveränderlich; Snapshot ist Zwischenstand.
16. **Blob Store und Cleanup?** Binärdaten liegen im Blob Store. Cleanup Policy markiert/löscht,
    "Compact blob store" gibt Platz frei (je nach Blob-Store-Typ und Version).
17. **Rechte?** Rollen mit minimalen Privilegien: CI schreibt, Deployment liest.
18. **Backup?** Datenbank und Blob Store konsistent zueinander sichern, Restore testen.
19. **Community Edition?** Hat Nutzungslimits (Komponenten, Requests pro Tag). Aktuelle Werte in
    der Sonatype-Doku nachsehen.
20. **Dependency Confusion?** Interne Paketnamen könnten aus öffentlichen Quellen gezogen werden.
    Schutz: Routing Rules, eigene Namensräume, Reihenfolge in Groups, gepinnte Hashes.
21. **Promotion?** Dasselbe Binary von "candidate" nach "released" heben, nicht neu bauen.

## Ansible
22. **Warum Ansible?** Agentenlos über SSH, deklarative Module, YAML.
23. **Idempotenz?** Mehrfaches Ausführen führt zum selben Zustand. Module statt `command`;
    sonst `creates`, `changed_when`.
24. **Inventory, Playbook, Rolle?** Wo; was in welcher Reihenfolge; wiederverwendbarer Baustein.
25. **Variablen-Priorität?** Role defaults sind am schwächsten, Extra Vars (`-e`) am stärksten.
26. **Handler?** Läuft nur, wenn eine Task Änderung meldet, am Ende des Plays. Im Lab bewusst
    direkter Neustart, weil direkt danach der Health-Check kommt.
27. **block/rescue/always?** Fehlerbehandlung wie try/except/finally.
28. **Vault?** Verschlüsselte Variablen; `no_log: true` gegen Ausgabe im Log.
29. **Check Mode?** `--check --diff` zeigt geplante Änderungen (nicht jede Task unterstützt das).
30. **Viele Kunden?** Ein Inventory je Kunde, gemeinsame Rollen, Unterschiede nur in Variablen,
    Rollen versionieren, erst Test, dann `serial`.

## Linux, Netz, Docker, Git
31. **Dienst startet nicht?** `systemctl status`, `journalctl -u`, Port (`ss -tlnp`), Rechte,
    Platte (`df -h`), Speicher.
32. **Netzwerk eingrenzen?** DNS, Route, Port (`nc -vz`), Firewall, TLS-Zertifikat, Anwendung.
33. **systemd Unit?** `ExecStart`, `User`, `Restart=on-failure`, `WantedBy=multi-user.target`.
34. **Image vs. Container, Multi-Stage?** Vorlage vs. laufende Instanz; Build-Werkzeuge nicht im
    Laufzeit-Image.
35. **merge vs. rebase, revert vs. reset?** merge erhält Historie, rebase schreibt sie neu;
    revert macht per neuem Commit rückgängig (geteilte Branches), reset verschiebt den Zeiger.

## Python
36. **venv und Wheel?** Isolierte Umgebung; vorgebautes Installationspaket.
37. **Exit-Codes?** 0 = Erfolg; die Pipeline bricht sonst ab.
38. **subprocess sicher?** Argumentliste, `check=True`, kein `shell=True` mit Fremdeingaben.
39. **Fehlerbehandlung bei APIs?** Timeouts, gezielte Exceptions, Pagination, Wiederholen nur bei
    sicheren Fällen.
40. **Liste, Tupel, Set, Dict?** veränderlich; unveränderlich; eindeutig; Schlüssel-Wert.

## Betrieb, Sicherheit, Auslieferung
41. **Deployment-Strategien?** Recreate, Rolling, Blue/Green, Canary - Abwägung Ausfallzeit,
    Ressourcen, Risiko.
42. **Ausliefern ohne Internet beim Kunden?** Vollständiges Bundle mit Abhängigkeiten, Prüfsumme
    und Signatur, definierter Transferweg, Installation offline, Protokoll. (Genau dein
    Wheelhouse.) Eine Prüfsumme vom selben Server schützt vor Übertragungsfehlern, aber nicht vor
    einem kompromittierten Server - dafür Signaturen.
43. **Monitoring?** Verfügbarkeit, Fehler, Latenz, Auslastung; Alarme nur, wenn jemand handeln
    muss.
44. **Härtung?** Minimale Rechte, Patches, nur nötige Dienste, SSH-Schlüssel, TLS, Logging.
45. **GitLab CI vs. Jenkins?** GitLab integriert, YAML, Runner. Jenkins sehr flexibel, Plugins,
    mehr Pflegeaufwand.
