# 🎅 Santa Delivery App 🎄

Eine vollständige Web-Applikation zur Optimierung von Santas Geschenke-Lieferroute mit VRPTW (Vehicle Routing Problem with Time Windows) und Multi-Trip-Support.

**UPDATED VERSION** - Unterstützt jetzt sowohl die alte als auch die neue Datenstruktur!

## Features

- **Intelligentes Routing**: Nearest Neighbor Heuristik mit automatischem Multi-Trip-Support
- **Geschenk-Katalog**: Automatisches Lookup von Gewicht/Volumen aus offiziellem Katalog
- **Geocoding-Support**: Konvertiert Adressen automatisch in Koordinaten (Nominatim API)
- **Zeitfenster-Beachtung**: Lieferungen nur zwischen 22:00 und 05:00 Lokalzeit
- **Kapazitäts-Management**: Automatische Rückkehr zum Nordpol bei Überschreitung von Gewicht/Volumen
- **Energie-System**: Optimierte Energieverwaltung (200 Einheiten, 1 per 100km)
- **Interaktive Karte**: Leaflet-basierte Visualisierung aller Lieferungen
- **Neues Score-System**: Aktualisierte Bonuspunkte und Strafen
- **Dashboard**: Übersichtliche Statistiken und Metriken
- **Flexibles Datenformat**: Unterstützt beide CSV-Formate (mit/ohne Koordinaten)

## Tech Stack

- **Backend**: Python + Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Mapping**: Leaflet.js
- **Geocoding**: Nominatim (OpenStreetMap)
- **Data**: CSV + JSON

## Projektstruktur

```
biXSantatest/
├── app.py                          # Flask-Hauptanwendung
├── test_app.py                     # Test-Version (100 Kinder)
├── requirements.txt                # Python-Abhängigkeiten
├── data/
│   ├── children_10000.csv          # 10.000 Kinder (neue Struktur)
│   ├── santa_children_1500.csv     # 1500 Kinder (alte Struktur)
│   ├── gifts_catalog.csv           # Geschenk-Katalog mit Metadaten
│   ├── santa_depot.csv             # Nordpol-Depot
│   ├── game_settings.json          # Spiel-Parameter (aktualisiert!)
│   └── geocode_cache.json          # Geocoding-Cache (automatisch)
├── utils/
│   ├── datamodel.py                # Datenmodelle und Lade-Funktionen
│   ├── gifts.py                    # Geschenk-Katalog Manager
│   ├── geocode.py                  # Geocoding-Service (Nominatim)
│   ├── routing.py                  # Routing-Engine (VRPTW)
│   ├── timezones.py                # Zeitfenster-Verwaltung
│   ├── energy.py                   # Energie-System
│   ├── capacity.py                 # Kapazitäts-Tracking
│   └── scoring.py                  # Score-Berechnung (aktualisiert!)
├── templates/
│   ├── index.html                  # Dashboard
│   └── map.html                    # Karten-Ansicht
└── static/
    └── style.css                   # Styling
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

## Spielregeln (AKTUALISIERT!)

### Schlitten-Parameter
- Geschwindigkeit: **40.000 km/h** ⚡ (Hyperschall-Rentiermodus!)
- Max. Gewicht: 300 kg
- Max. Volumen: 800 L
- Stoppzeit: 20 Sekunden pro Kind
- Max. Energie: **200 Einheiten** 🔋
- Verbrauch: **1 Einheit pro 100 km** (optimiert!)

### Zeitfenster
- Lokale Lieferzeit: 22:00 - 05:00
- Zu früh = Warten erforderlich
- Zu spät = Strafe

### Kohle für unartige Kinder
- Gewicht: 0,2 kg
- Volumen: **0,1 L** (kompaktere Kohle!)

### Geschenk-Katalog
Die App nutzt jetzt einen offiziellen Geschenk-Katalog (`gifts_catalog.csv`):
- Automatisches Lookup von Gewicht und Volumen
- Über 20 verschiedene Geschenke
- Fallback auf Standardwerte wenn Geschenk nicht im Katalog

### Score-System (NEU!)

**Bonuspunkte:**
- +150 für alle Kinder beliefert 🎁
- +40 für alle Zeitfenster eingehalten ⏰
- +20 für keine Kapazitätsverstöße ⚖️
- +20 für optimale Anzahl Trips (< 250) 🛷
- +10 für keine Energie-Crashs ⚡

**Strafpunkte:**
- -40 pro verspätete Lieferung ⏰
- -20 pro Kapazitätsverstoß ⚖️
- -10 pro Energie-Erschöpfung 🔋
- -100 pro nicht beliefertes Kind ❌

**Maximaler Score:** 240 Punkte (bei perfekter Ausführung)

## Datenformate

### Neue CSV-Struktur (children_10000.csv)
Die App unterstützt das neue Format mit Adressen:
```csv
Kind,Adresse,Wunsch,War artig
Max Müller,"Hauptstraße 1, Berlin, Germany",Drone,1
Anna Schmidt,"Baker Street 221B, London, UK",Teddy Bear,0
```

**Geocoding:** Adressen werden automatisch in Koordinaten umgewandelt (optional, via Nominatim API)

### Alte CSV-Struktur (santa_children_1500.csv)
Unterstützt auch die alte Struktur mit Koordinaten:
```csv
child_id,name,address,city,country,latitude,longitude,timezone,wishlist_item,gift_weight_kg,gift_volume_l,nice,delivery_window_start_local,delivery_window_end_local
```

**Auto-Detection:** Die App erkennt automatisch welches Format vorliegt!

### Geschenk-Katalog (gifts_catalog.csv)
```csv
Geschenk,Gewicht,Volumen
Drone,1.5,15.0
Teddy Bear,0.5,8.0
```

## Routing-Algorithmus

Die App verwendet einen mehrstufigen Ansatz:

1. **Geschenk-Lookup**: Gewicht/Volumen aus Katalog laden
2. **Geocoding** (optional): Adressen in Koordinaten umwandeln
3. **Nearest Neighbor**: Wähle nächstgelegenes Kind mit verfügbarer Kapazität
4. **Constraint-Prüfung**:
   - Gewicht/Volumen im Limit?
   - Genug Energie verfügbar?
   - Zeitfenster erreichbar?
5. **Multi-Trip**: Automatische Rückkehr zum Depot bei Kapazitätsende
6. **Reload**: 15 Minuten Ladezeit + volle Energie am Nordpol

## Geocoding

Die App unterstützt optionales Geocoding:

```python
# Mit Geocoding (langsam, aber genau)
settings, depot, children = load_all_data(geocode=True)

# Ohne Geocoding (schnell, benötigt Koordinaten in CSV)
settings, depot, children = load_all_data(geocode=False)
```

- Nutzt Nominatim API (OpenStreetMap)
- Automatisches Caching in `data/geocode_cache.json`
- Rate-Limiting (1 Request/Sekunde)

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