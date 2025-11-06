# 🎅 Santa Delivery App 🎄

Eine vollständige Web-Applikation zur Optimierung von Santas Geschenke-Lieferroute mit VRPTW (Vehicle Routing Problem with Time Windows) und Multi-Trip-Support.

## Features

- **Intelligentes Routing**: Nearest Neighbor Heuristik mit automatischem Multi-Trip-Support
- **Zeitfenster-Beachtung**: Lieferungen nur zwischen 22:00 und 05:00 Lokalzeit
- **Kapazitäts-Management**: Automatische Rückkehr zum Nordpol bei Überschreitung von Gewicht/Volumen
- **Energie-System**: Realistische Energieverwaltung mit Verbrauch pro Kilometer
- **Interaktive Karte**: Leaflet-basierte Visualisierung aller 1500 Lieferungen
- **Score-System**: Bonuspunkte und Strafen basierend auf Lieferperformance
- **Dashboard**: Übersichtliche Statistiken und Metriken

## Tech Stack

- **Backend**: Python + Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Mapping**: Leaflet.js
- **Data**: CSV + JSON

## Projektstruktur

```
biXSantatest/
├── app.py                          # Flask-Hauptanwendung
├── requirements.txt                # Python-Abhängigkeiten
├── data/
│   ├── santa_children_1500.csv    # 1500 Kinder mit Adressen
│   ├── santa_depot.csv            # Nordpol-Depot
│   └── game_settings.json         # Spiel-Parameter
├── utils/
│   ├── datamodel.py               # Datenmodelle und Lade-Funktionen
│   ├── routing.py                 # Routing-Engine (VRPTW)
│   ├── timezones.py               # Zeitfenster-Verwaltung
│   ├── energy.py                  # Energie-System
│   ├── capacity.py                # Kapazitäts-Tracking
│   └── scoring.py                 # Score-Berechnung
├── templates/
│   ├── index.html                 # Dashboard
│   └── map.html                   # Karten-Ansicht
└── static/
    └── style.css                  # Styling
```

## Installation & Start

### 1. Dependencies installieren

```bash
pip install -r requirements.txt
```

### 2. Anwendung starten

```bash
python app.py
```

### 3. Im Browser öffnen

- **Dashboard**: http://127.0.0.1:5000/
- **Karte**: http://127.0.0.1:5000/map

## Spielregeln

### Schlitten-Parameter
- Geschwindigkeit: 25.000 km/h
- Max. Gewicht: 300 kg
- Max. Volumen: 800 L
- Stoppzeit: 20 Sekunden pro Kind
- Max. Energie: 150 Einheiten
- Verbrauch: 2 Einheiten pro 100 km

### Zeitfenster
- Lokale Lieferzeit: 22:00 - 05:00
- Zu früh = Warten erforderlich
- Zu spät = Strafe

### Kohle für unartige Kinder
- Gewicht: 0,2 kg
- Volumen: 0,5 L

### Score-System

**Bonuspunkte:**
- +100 für alle Kinder beliefert
- +20 für alle Zeitfenster eingehalten
- +10 für keine Verstöße
- +1 pro 100 km gespart

**Strafpunkte:**
- -50 pro verspätete Lieferung
- -20 pro Kapazitätsverstoß
- -30 pro Energie-Erschöpfung

## Routing-Algorithmus

Die App verwendet einen mehrstufigen Ansatz:

1. **Nearest Neighbor**: Wähle nächstgelegenes Kind mit verfügbarer Kapazität
2. **Constraint-Prüfung**:
   - Gewicht/Volumen im Limit?
   - Genug Energie für Hin- und Rückfahrt?
   - Zeitfenster erreichbar?
3. **Multi-Trip**: Automatische Rückkehr zum Depot bei Kapazitätsende
4. **Reload**: 15 Minuten Ladezeit + volle Energie am Nordpol

## API-Endpunkte

- `GET /` - Dashboard
- `GET /map` - Karten-Ansicht
- `GET /api/route` - GeoJSON-Route
- `GET /api/stats` - Statistiken & Score

## Entwicklung

Das Projekt wurde entwickelt für das Santa Delivery Optimization Challenge und demonstriert:

- Komplexe Routing-Algorithmen (VRPTW)
- Zeitzone-Handling über mehrere Kontinente
- Multi-Constraint-Optimierung
- Interactive Web-Visualisierung
- RESTful API-Design

## Autor

Entwickelt mit Claude Code für das Santa Delivery Game 2024 🎅