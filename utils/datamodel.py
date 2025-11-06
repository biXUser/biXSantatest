"""
Data models and loading functions for Santa Delivery App
Supports both old format (with coordinates) and new format (addresses only)
"""
import csv
import json
import os
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime, time

from utils.gifts import get_catalog
from utils.geocode import get_geocoder
from utils.paths import get_data_path


@dataclass
class Child:
    """Represents a child to deliver gifts to"""
    child_id: int
    name: str
    address: str
    city: str
    country: str
    latitude: Optional[float]
    longitude: Optional[float]
    timezone: str
    wishlist_item: str
    gift_weight_kg: float
    gift_volume_l: float
    nice: bool
    delivery_window_start_local: time
    delivery_window_end_local: time

    def __post_init__(self):
        """Calculate total weight and volume including coal for naughty children"""
        self.total_weight_kg = self.gift_weight_kg
        self.total_volume_l = self.gift_volume_l

    def has_coordinates(self) -> bool:
        """Check if child has valid coordinates"""
        return self.latitude is not None and self.longitude is not None


@dataclass
class Depot:
    """Represents the North Pole depot"""
    name: str
    latitude: float
    longitude: float
    reload_time_min: float
    energy_refill: bool


@dataclass
class GameSettings:
    """Game settings and parameters"""
    depot: Dict
    sleigh: Dict
    reload: Dict
    time_windows: Dict
    naughty_coal: Dict
    penalties: Dict
    bonuses: Dict

    @property
    def sleigh_speed_kmh(self):
        return self.sleigh['v_kmh']

    @property
    def max_weight_kg(self):
        return self.sleigh['max_weight_kg']

    @property
    def max_volume_l(self):
        return self.sleigh['max_volume_l']

    @property
    def turn_time_sec(self):
        return self.sleigh['turn_time_sec']

    @property
    def energy_max(self):
        return self.sleigh['energy_max']

    @property
    def energy_per_100km(self):
        return self.sleigh['energy_per_100km']

    @property
    def optimal_trips_threshold(self):
        return self.reload.get('optimal_trips_threshold', 250)


def load_game_settings(filepath: str = None) -> GameSettings:
    """Load game settings from JSON file"""
    if filepath is None:
        filepath = get_data_path('game_settings.json')
    with open(filepath, 'r') as f:
        data = json.load(f)
    return GameSettings(**data)


def load_depot(filepath: str = None) -> Depot:
    """Load depot information from CSV file"""
    if filepath is None:
        filepath = get_data_path('santa_depot.csv')
    with open(filepath, 'r') as f:
        reader = csv.DictReader(f)
        row = next(reader)
        return Depot(
            name=row['name'],
            latitude=float(row['latitude']),
            longitude=float(row['longitude']),
            reload_time_min=float(row['reload_time_min']),
            energy_refill=bool(int(row['energy_refill']))
        )


def parse_time(time_str: str) -> time:
    """Parse time string in HH:MM format"""
    hour, minute = map(int, time_str.split(':'))
    return time(hour, minute)


def detect_csv_format(filepath: str) -> str:
    """
    Detect CSV format (old vs new)

    Args:
        filepath: Path to children CSV

    Returns:
        'old' if has latitude/longitude columns, 'new' if address-only
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames

        if 'latitude' in headers or 'longitude' in headers:
            return 'old'
        elif 'Kind' in headers or 'Adresse' in headers:
            return 'new'
        else:
            return 'unknown'


def estimate_timezone(country: str) -> str:
    """Estimate timezone from country name (simplified mapping)"""
    country_lower = country.lower().strip()

    timezone_map = {
        'usa': 'America/New_York', 'united states': 'America/New_York',
        'canada': 'America/Toronto', 'mexico': 'America/Mexico_City',
        'brazil': 'America/Sao_Paulo', 'argentina': 'America/Argentina/Buenos_Aires',
        'uk': 'Europe/London', 'united kingdom': 'Europe/London',
        'germany': 'Europe/Berlin', 'france': 'Europe/Paris',
        'spain': 'Europe/Madrid', 'italy': 'Europe/Rome',
        'poland': 'Europe/Warsaw', 'russia': 'Europe/Moscow',
        'china': 'Asia/Shanghai', 'japan': 'Asia/Tokyo',
        'india': 'Asia/Kolkata', 'australia': 'Australia/Sydney',
        'new zealand': 'Pacific/Auckland', 'south africa': 'Africa/Johannesburg',
        'egypt': 'Africa/Cairo', 'singapore': 'Asia/Singapore',
    }

    return timezone_map.get(country_lower, 'UTC')


def load_children_old_format(filepath: str, settings: GameSettings, gift_catalog) -> List[Child]:
    """Load children from OLD format CSV (with coordinates)"""
    children = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            wishlist_item = row['wishlist_item']
            is_nice = bool(int(row['nice']))

            if is_nice:
                gift_weight = gift_catalog.get_weight(wishlist_item, default=float(row['gift_weight_kg']))
                gift_volume = gift_catalog.get_volume(wishlist_item, default=float(row['gift_volume_l']))
            else:
                gift_weight = settings.naughty_coal['weight_kg']
                gift_volume = settings.naughty_coal['volume_l']

            child = Child(
                child_id=int(row['child_id']),
                name=row['name'],
                address=row['address'],
                city=row['city'],
                country=row['country'],
                latitude=float(row['latitude']),
                longitude=float(row['longitude']),
                timezone=row['timezone'],
                wishlist_item=wishlist_item,
                gift_weight_kg=gift_weight,
                gift_volume_l=gift_volume,
                nice=is_nice,
                delivery_window_start_local=parse_time(row['delivery_window_start_local']),
                delivery_window_end_local=parse_time(row['delivery_window_end_local'])
            )

            child.total_weight_kg = gift_weight
            child.total_volume_l = gift_volume
            children.append(child)

    return children


def load_children_new_format(filepath: str, settings: GameSettings, gift_catalog, geocode: bool = False) -> List[Child]:
    """Load children from NEW format CSV (addresses only, optional geocoding)"""
    children = []
    geocoder = get_geocoder() if geocode else None

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for idx, row in enumerate(reader, 1):
            # Support both German and English column names
            name = row.get('Kind') or row.get('name') or row.get('Name') or f"Child {idx}"
            address = row.get('Adresse') or row.get('address') or row.get('Address') or ""
            wishlist = row.get('Wunsch') or row.get('wishlist') or row.get('Wishlist') or "Toy"
            nice_str = row.get('War artig') or row.get('nice') or row.get('Nice') or '1'

            # Parse nice/naughty
            is_nice = nice_str.lower() in ('1', 'true', 'yes', 'ja', 'y')

            # Get gift metadata
            if is_nice:
                gift_weight = gift_catalog.get_weight(wishlist, default=1.0)
                gift_volume = gift_catalog.get_volume(wishlist, default=5.0)
            else:
                gift_weight = settings.naughty_coal['weight_kg']
                gift_volume = settings.naughty_coal['volume_l']

            # Extract city and country from address
            address_parts = [p.strip() for p in address.split(',')]
            if len(address_parts) >= 3:
                street = ', '.join(address_parts[:-2])
                city = address_parts[-2]
                country = address_parts[-1]
            elif len(address_parts) == 2:
                street = address_parts[0]
                city = ""
                country = address_parts[1]
            else:
                street = address
                city = ""
                country = ""

            # Geocode if enabled
            lat, lon = None, None
            if geocoder and address:
                coords = geocoder.geocode(street, city, country)
                if coords:
                    lat, lon = coords

            timezone = estimate_timezone(country)

            child = Child(
                child_id=idx,
                name=name,
                address=street,
                city=city,
                country=country,
                latitude=lat,
                longitude=lon,
                timezone=timezone,
                wishlist_item=wishlist,
                gift_weight_kg=gift_weight,
                gift_volume_l=gift_volume,
                nice=is_nice,
                delivery_window_start_local=time(22, 0),
                delivery_window_end_local=time(5, 0)
            )

            child.total_weight_kg = gift_weight
            child.total_volume_l = gift_volume
            children.append(child)

    return children


def load_children(filepath: str = None,
                  settings: GameSettings = None,
                  geocode: bool = False) -> List[Child]:
    """Load children from CSV file (auto-detects format)"""
    if filepath is None:
        filepath = get_data_path('santa_children_1500.csv')

    if settings is None:
        settings = load_game_settings()

    gift_catalog = get_catalog()
    format_type = detect_csv_format(filepath)
    print(f"Detected CSV format: {format_type}")

    if format_type == 'old':
        return load_children_old_format(filepath, settings, gift_catalog)
    elif format_type == 'new':
        return load_children_new_format(filepath, settings, gift_catalog, geocode)
    else:
        raise ValueError(f"Unknown CSV format in {filepath}")


def load_all_data(children_file: str = None, geocode: bool = False):
    """Load all data files and return as tuple"""
    settings = load_game_settings()
    depot = load_depot()

    # Try to find children file
    if children_file is None:
        possible_files = [
            get_data_path('children_10000.csv'),
            get_data_path('santa_children_1500.csv'),
        ]

        for f in possible_files:
            if os.path.exists(f):
                children_file = f
                break

    if children_file is None:
        # Default to old format
        children_file = get_data_path('santa_children_1500.csv')

    print(f"Loading children from: {children_file}")
    children = load_children(children_file, settings, geocode)

    return settings, depot, children
