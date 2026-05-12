# Technische Dokumentation: Fußball-Tracking & Analyse-System

Dieses Dokument beschreibt die Funktionsweise, die Algorithmen und die Logik des entwickelten Python-Skripts zur Extraktion von Spieldaten für Unity.

## 1. Systemübersicht
Das Skript ist eine **Multi-Stage-Pipeline**, die Videodaten in strukturierte 3D-Koordinaten (JSON) umwandelt. Es kombiniert Computer Vision (Sehen) mit statistischer Datenanalyse (Logik).

---

## 2. Kern-Funktionen (Features)

* **Duales Tracking:** Simultane Verfolgung von Spielern (YOLOv8) und Spielfeld-Merkmalen (Keypoints).
* **Perspektivische Transformation:** Umrechnung von Kamerapixeln in echte Weltkoordinaten (Meter) via Homographie.
* **Intelligente Ball-Filterung:** Aussortieren von Rauschen und kleinen Objekten durch Flächenanalyse.
* **Automatische Rollenzuweisung:** KI-gestützte Unterscheidung zwischen Teams, Schiedsrichter und Torhütern.
* **Daten-Validierung (Post-Processing):** Entfernung von "Geister-IDs" und Glättung von Trikotfarben-Flackern.
* **Unity-Ready Export:** JSON-Ausgabe mit korrekten Datentypen (`int`, `float`).

---

## 3. Verwendete Algorithmen & Modelle

### A. Computer Vision (Objekterkennung)
* **YOLOv8 (You Only Look Once):** Erkennt Spieler-Bounding-Boxes in Echtzeit.
* **BoT-SORT:** Ein Tracking-Algorithmus, der Bewegungsvorhersagen (Kalman-Filter) nutzt, um IDs auch bei Verdeckungen stabil zu halten.
* **Pitch Detection:** Ein spezialisiertes Modell zur Identifizierung von Spielfeldmarkierungen (Ecken, Strafräume).

### B. Mathematik & Geometrie
* **Homographie ($H$):** Projektion der Bildebene auf das 2D-Spielfeldmodell.
* **RANSAC:** Iterative Methode zur Schätzung der Homographie-Matrix, die Fehlmessungen der Feldpunkte ignoriert.

### C. Maschinelles Lernen
* **K-Means Clustering:** Gruppiert Trikotfarben (HSV-Werte) in drei Hauptcluster (Team A, Team B, Referee), ohne manuelle Farbvorgaben.

---

## 4. Funktionsweise: Der 5-Phasen-Prozess

| Phase | Bezeichnung | Beschreibung |
| :--- | :--- | :--- |
| **1** | **Initialisierung** | Laden der Modelle, Vorbereiten der Videostreams und Verzeichnisse. |
| **2** | **Deep Scan** | YOLO-Detektion, Tracking und Extraktion von Farbwerten (HSV) pro ID. |
| **3** | **Rollen-Logik** | **Constraints:** Torhüter werden über ihre Position ($x < 10m$ oder $x > 95m$) fixiert; Referee als kleinste Farbgruppe definiert. |
| **4** | **Post-Processing** | Löschen von IDs, die kürzer als 0.5s existieren (Ghost-Filter). |
| **5** | **Export** | Finales Rendering des Debug-Videos und Schreiben der bereinigten JSON-Datei. |

---

## 5. Die Logik-Hierarchie (Entscheidungsbaum)
Um Fehler zu minimieren, folgt das Skript einer festen Priorität:
1.  **Positions-Constraint:** Wer dauerhaft am Tor steht, ist ein **Goalkeeper** (ignoriert Trikotfarbe).
2.  **Statistik-Constraint:** Die kleinste Gruppe im Mittelfeld ist der **Referee**.
3.  **Farb-Constraint:** Die restlichen Spieler werden nach Sättigung (Weiß vs. Farbe) den **Teams** zugeordnet.

---

## 6. Debug-Statusmeldungen
Das Skript gibt während der Ausführung detaillierte Statusberichte aus:
* `STATUS: X/Y Frames analysiert...`
* `STATUS: Torhüter identifiziert (Links: ID X, Rechts: ID Y)`
* `STATUS: X 'Geister-IDs' entfernt.`
* `DONE: Ergebnisse gespeichert.`
