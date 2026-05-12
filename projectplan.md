# YOLOBall - Fußball-Analyse-System

Kaan Günsoy, Yasin Atabey

## Projektübersicht

**YOLOBall** ist ein integriertes System zur Echtzeitanalyse von Fußballspielen mittels Computer Vision und Deep Learning. Das System kombiniert eine Unity-basierte Visualisierung mit Python-basierten KI-Modellen zur Spielerdetekton, Ballverfolgung und Spielfeld-Erkennung.

---

## Projektziele

- Automatische Spielerdetektion in Live-Fußballvideos
- Echtzeit-Ballverfolgung und Tracking
- Spielfeldkalibrierung und Erkennung
- Daten-Visualisierung in einer interaktiven 3D-Umgebung (Unity)
- Echtzeit-Kommunikation zwischen Python-Backend und Unity-Frontend
- Statistiken und Analyse-Metriken generieren

---

## Hauptfeatures

### 1. **Spieler-Detektion & Tracking**
   - Automatische Identifikation aller Spieler auf dem Platz
   - Team-Unterscheidung (Team 1 vs. Team 2) durch Trikot-Farben
   - Eindeutige Spieler-IDs für konsistentes Tracking über Frames hinweg
   - Live-Heatmap-Generierung für Spielerbewegungen

### 2. **Ball-Verfolgung**
   - Echtzeit-Ballerkennung
   - Position und Bewegungsverlauf tracken
   - Ball-Flugbahn-Vorhersage (optional)

### 3. **Spielfeld-Erkennung & Kalibrierung**
   - Automatische Feldlinienerkennung
   - Perspektiv-Korrektur für akkurate Positionsberechnung
   - Koordinaten-Mapping: Bild → Spielfeld

### 4. **3D-Visualisierung (Unity)**
   - Echtzeit-Darstellung der Spielerpositionen
   - Visuelles Spielfeld-Modell
   - Ball-Position und Bewegung anzeigen
   - Interaktive Kamera-Ansichten

### 5. **Statistik & Analyse**
   - Passquoten
   - Ballbesitz-Prozentsatz
   - Laufstrecken der Spieler
   - Dribbling-Analysen
   - Torschuss-Erkennung

### 6. **Echtzeit-Kommunikation**
   - UDP-basierte Datenübertragung zwischen Python und Unity
   - Low-Latency-Datenfluss für Live-Analyse

---

##  Verwendete Algorithmen & KI-Modelle

### Computer Vision & Deep Learning

| Algorithmus | Zweck | Modell |
|---|---|---|
| **YOLO v8 (You Only Look Once)** | Spieler & Ball Detektion | `player_detector.pt` |
| **Ball Tracking** | Kontinuierliche Ball-Verfolgung | Custom Tracker Object |
| **Cascade Classifier / Hough Circle Transform** | Spielfeld-Linienerkennung | OpenCV (Standard) |
| **Perspective Transform** | Feldkoordinaten-Mapping | Homographie-Matrix |
| **Deep Sort / ByteTrack** | Multi-Object Tracking (MOT) | Custom Implementierung |

### Pitch Detection

| Komponente | Algorithmus |
|---|---|
| **Pitch Detection** | Custom CNN/Segmentation | `pitchDetection.pt` |
| **Line Detection** | Hough Lines Transform |
| **Corner Detection** | Harris Corner Detection oder Feature Matching |

### Tracking-Algorithmen

- **Centroid-Tracking**: Einfaches Tracking über Rahmen-zu-Rahmen-Detektion
- **Kalman-Filter**: Vorhersage von Spieler-Positionen
- **Hungarian Algorithm**: Optimale Zuordnung zwischen Detektionen und Tracks

---

## Meilenste

### Phase 1: Grundinfrastruktur & Datenfluss
- [x] UDP-Kommunikation zwischen Python und Unity einrichten
- [x] Basis-Datenstruktur für Spieler- und Ballpositionen definieren
- [x] Docker-Setup testen und dokumentieren
- [x] Entwicklungsumgebung vollständig konfigurieren

**Ziel**: Nahtlose Kommunikation zwischen Python-Backend und Unity-Frontend

---

### Phase 2: Spielfdeldanalyse
- [x] Spielfeld-Erkennungsmodell optimieren (`pitchDetection.pt`)
- [x] Feldlinien-Detektion implementieren
- [ ] Perspektiv-Transformation / Homographie-Kalibrierung
- [ ] Feldkoordinaten-Mapping testen

**Ziel**: Akkurate Pitch-Erkennung und Koordinaten-Mapping

---

### Phase 3: Spieler-Detektion & Tracking
- [x] YOLO-Modell (`player_detector.pt`) integrieren und testen
- [ ] Team-Unterscheidung nach Trikot-Farben implementieren
- [ ] Multi-Object-Tracking (MOT) / Deep Sort einbinden
- [ ] Tracking über mehrere Frames validieren

**Ziel**: Zuverlässige Spieler-Erkennung und konsistentes Tracking

---

### Phase 4: Ball-Verfolgung
- [ ] Ball-Detektionsmodell trainieren/integrieren
- [ ] Ball-Tracking-Algorithmus implementieren
- [ ] Flugbahn-Vorhersage (optional)
- [ ] Echtzeit-Performance-Tests

**Ziel**: Robuste Ball-Verfolgung in Live-Videos

---

### Phase 5: 3D-Visualisierung & Unity-Integration
- [ ] Spielfeld-Modell in Unity aufbauen
- [ ] Echtzeit-Positionen von Spielern und Ball darstellen
- [ ] Interaktive Kamera-Steuerung implementieren
- [ ] Visualisierungsperformance optimieren

**Ziel**: Interaktive 3D-Darstellung der Spielanalyse

---

### Phase 6: Statistik & Analyse-Features
- [ ] Passquoten berechnen
- [ ] Ballbesitz-Prozentsatz tracken
- [ ] Spieler-Laufstrecken ermitteln
- [ ] Dribbling- und Torschuss-Erkennung implementieren
- [ ] Dashboard für Metriken-Anzeige

**Ziel**: Umfassende Analyse-Metriken und Statistiken

---

