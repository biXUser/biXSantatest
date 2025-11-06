"""
Geocoding utilities for converting addresses to coordinates
Uses Nominatim API (OpenStreetMap) with caching and rate limiting
"""
import json
import time
import os
from typing import Tuple, Optional
from urllib.parse import quote
from urllib.request import urlopen, Request
from urllib.error import URLError

from utils.paths import get_data_path


class Geocoder:
    """Geocode addresses to latitude/longitude coordinates"""

    def __init__(self, cache_file: str = None):
        """
        Initialize geocoder with cache

        Args:
            cache_file: Path to cache file
        """
        if cache_file is None:
            cache_file = get_data_path('geocode_cache.json')
        self.cache_file = cache_file
        self.cache = {}
        self.last_request_time = 0
        self.rate_limit_delay = 1.0  # Nominatim requires 1 second between requests
        self._load_cache()

    def _load_cache(self):
        """Load geocoding cache from file"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
                print(f"Loaded {len(self.cache)} cached geocoding results")
            except Exception as e:
                print(f"Error loading geocode cache: {e}")
                self.cache = {}

    def _save_cache(self):
        """Save geocoding cache to file"""
        try:
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving geocode cache: {e}")

    def _respect_rate_limit(self):
        """Ensure we don't exceed Nominatim's rate limit"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self.last_request_time = time.time()

    def geocode_nominatim(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Geocode address using Nominatim API

        Args:
            address: Address string

        Returns:
            Tuple of (latitude, longitude) or None if failed
        """
        try:
            # Respect rate limit
            self._respect_rate_limit()

            # Build URL
            encoded_address = quote(address)
            url = f"https://nominatim.openstreetmap.org/search?q={encoded_address}&format=json&limit=1"

            # Make request with proper headers
            headers = {
                'User-Agent': 'SantaDeliveryApp/1.0 (Educational Project)'
            }
            request = Request(url, headers=headers)

            # Get response
            with urlopen(request, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))

                if data and len(data) > 0:
                    lat = float(data[0]['lat'])
                    lon = float(data[0]['lon'])
                    return (lat, lon)

        except URLError as e:
            print(f"Network error geocoding '{address}': {e}")
        except Exception as e:
            print(f"Error geocoding '{address}': {e}")

        return None

    def geocode(self, address: str, city: str = "", country: str = "") -> Optional[Tuple[float, float]]:
        """
        Geocode an address with caching

        Args:
            address: Street address
            city: City name
            country: Country name

        Returns:
            Tuple of (latitude, longitude) or None if failed
        """
        # Build full address
        parts = [p for p in [address, city, country] if p]
        full_address = ", ".join(parts)

        # Check cache
        cache_key = full_address.lower().strip()
        if cache_key in self.cache:
            coords = self.cache[cache_key]
            return (coords['lat'], coords['lon'])

        # Geocode
        print(f"Geocoding: {full_address}")
        result = self.geocode_nominatim(full_address)

        if result:
            # Cache result
            self.cache[cache_key] = {
                'lat': result[0],
                'lon': result[1]
            }
            self._save_cache()

        return result

    def geocode_batch(self, addresses: list, progress_callback=None) -> dict:
        """
        Geocode multiple addresses

        Args:
            addresses: List of address tuples (address, city, country)
            progress_callback: Optional callback function(current, total)

        Returns:
            Dictionary mapping address to (lat, lon)
        """
        results = {}
        total = len(addresses)

        for i, (address, city, country) in enumerate(addresses, 1):
            full_address = f"{address}, {city}, {country}"
            coords = self.geocode(address, city, country)

            if coords:
                results[full_address] = coords

            if progress_callback:
                progress_callback(i, total)

            # Print progress
            if i % 10 == 0:
                print(f"Geocoded {i}/{total} addresses")

        return results


# Global geocoder instance
_geocoder_instance = None


def get_geocoder(cache_file: str = None) -> Geocoder:
    """
    Get global geocoder instance (singleton pattern)

    Args:
        cache_file: Path to cache file

    Returns:
        Geocoder instance
    """
    global _geocoder_instance
    if _geocoder_instance is None:
        _geocoder_instance = Geocoder(cache_file)
    return _geocoder_instance
