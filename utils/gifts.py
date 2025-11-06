"""
Gift Catalog Manager for Santa Delivery App
Loads and manages the official gift catalog with weight and volume metadata
"""
import csv
from dataclasses import dataclass
from typing import Dict, Optional

from utils.paths import get_data_path


@dataclass
class Gift:
    """Represents a gift from the catalog"""
    name: str
    weight_kg: float
    volume_l: float


class GiftCatalog:
    """Manages the gift catalog"""

    def __init__(self, filepath: str = None):
        """
        Initialize gift catalog

        Args:
            filepath: Path to gifts catalog CSV file
        """
        if filepath is None:
            filepath = get_data_path('gifts_catalog.csv')
        self.gifts: Dict[str, Gift] = {}
        self.filepath = filepath
        self._load_catalog()

    def _load_catalog(self):
        """Load gifts from CSV file"""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Support both German and English column names
                    gift_name = row.get('Geschenk') or row.get('Gift') or row.get('gift')
                    weight = row.get('Gewicht') or row.get('Weight') or row.get('weight')
                    volume = row.get('Volumen') or row.get('Volume') or row.get('volume')

                    if gift_name and weight and volume:
                        gift = Gift(
                            name=gift_name.strip(),
                            weight_kg=float(weight),
                            volume_l=float(volume)
                        )
                        # Store with lowercase key for case-insensitive lookup
                        self.gifts[gift_name.strip().lower()] = gift

            print(f"Loaded {len(self.gifts)} gifts from catalog")

        except FileNotFoundError:
            print(f"Warning: Gift catalog not found at {self.filepath}")
            print("Creating empty catalog - will use default values")
        except Exception as e:
            print(f"Error loading gift catalog: {e}")
            print("Using empty catalog")

    def get_gift(self, gift_name: str) -> Optional[Gift]:
        """
        Get gift by name (case-insensitive)

        Args:
            gift_name: Name of the gift

        Returns:
            Gift object if found, None otherwise
        """
        if not gift_name:
            return None

        return self.gifts.get(gift_name.strip().lower())

    def get_weight(self, gift_name: str, default: float = 1.0) -> float:
        """
        Get weight of a gift

        Args:
            gift_name: Name of the gift
            default: Default weight if gift not found

        Returns:
            Weight in kg
        """
        gift = self.get_gift(gift_name)
        return gift.weight_kg if gift else default

    def get_volume(self, gift_name: str, default: float = 5.0) -> float:
        """
        Get volume of a gift

        Args:
            gift_name: Name of the gift
            default: Default volume if gift not found

        Returns:
            Volume in liters
        """
        gift = self.get_gift(gift_name)
        return gift.volume_l if gift else default

    def has_gift(self, gift_name: str) -> bool:
        """Check if gift exists in catalog"""
        return gift_name.strip().lower() in self.gifts

    def get_all_gifts(self) -> Dict[str, Gift]:
        """Get all gifts in the catalog"""
        return self.gifts

    def __len__(self):
        """Return number of gifts in catalog"""
        return len(self.gifts)


# Global catalog instance
_catalog_instance = None


def get_catalog(filepath: str = None) -> GiftCatalog:
    """
    Get global gift catalog instance (singleton pattern)

    Args:
        filepath: Path to gifts catalog CSV

    Returns:
        GiftCatalog instance
    """
    global _catalog_instance
    if _catalog_instance is None:
        _catalog_instance = GiftCatalog(filepath)
    return _catalog_instance
