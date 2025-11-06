"""
Data models and loading functions for Santa Delivery App
"""
import csv
import json
from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime, time


@dataclass
class Child:
    """Represents a child to deliver gifts to"""
    child_id: int
    name: str
    address: str
    city: str
    country: str
    latitude: float
    longitude: float
    timezone: str
    wishlist_item: str
    gift_weight_kg: float
    gift_volume_l: float
    nice: bool
    delivery_window_start_local: time
    delivery_window_end_local: time

    def __post_init__(self):
        """Calculate total weight and volume including coal for naughty children"""
        # This will be set after loading settings
        self.total_weight_kg = self.gift_weight_kg
        self.total_volume_l = self.gift_volume_l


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


def load_game_settings(filepath: str = 'data/game_settings.json') -> GameSettings:
    """Load game settings from JSON file"""
    with open(filepath, 'r') as f:
        data = json.load(f)
    return GameSettings(**data)


def load_depot(filepath: str = 'data/santa_depot.csv') -> Depot:
    """Load depot information from CSV file"""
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


def load_children(filepath: str = 'data/santa_children_1500.csv',
                  settings: GameSettings = None) -> List[Child]:
    """Load children from CSV file and apply coal weight/volume for naughty children"""
    children = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            child = Child(
                child_id=int(row['child_id']),
                name=row['name'],
                address=row['address'],
                city=row['city'],
                country=row['country'],
                latitude=float(row['latitude']),
                longitude=float(row['longitude']),
                timezone=row['timezone'],
                wishlist_item=row['wishlist_item'],
                gift_weight_kg=float(row['gift_weight_kg']),
                gift_volume_l=float(row['gift_volume_l']),
                nice=bool(int(row['nice'])),
                delivery_window_start_local=parse_time(row['delivery_window_start_local']),
                delivery_window_end_local=parse_time(row['delivery_window_end_local'])
            )

            # Apply coal for naughty children
            if not child.nice and settings:
                child.total_weight_kg = settings.naughty_coal['weight_kg']
                child.total_volume_l = settings.naughty_coal['volume_l']
            else:
                child.total_weight_kg = child.gift_weight_kg
                child.total_volume_l = child.gift_volume_l

            children.append(child)

    return children


def load_all_data():
    """Load all data files and return as tuple"""
    settings = load_game_settings()
    depot = load_depot()
    children = load_children(settings=settings)
    return settings, depot, children
