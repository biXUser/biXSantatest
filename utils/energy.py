"""
Energy management system for Santa's sleigh
"""


class EnergySystem:
    """Track and manage sleigh energy consumption"""

    def __init__(self, max_energy: float, energy_per_100km: float):
        """
        Initialize energy system

        Args:
            max_energy: Maximum energy capacity
            energy_per_100km: Energy consumed per 100 km
        """
        self.max_energy = max_energy
        self.energy_per_100km = energy_per_100km
        self.current_energy = max_energy

    def reset(self):
        """Reset energy to maximum"""
        self.current_energy = self.max_energy

    def consume(self, distance_km: float) -> bool:
        """
        Consume energy for a given distance

        Args:
            distance_km: Distance traveled in kilometers

        Returns:
            bool: True if enough energy was available, False if depleted
        """
        energy_needed = (distance_km / 100.0) * self.energy_per_100km

        if energy_needed > self.current_energy:
            self.current_energy = 0
            return False

        self.current_energy -= energy_needed
        return True

    def can_travel(self, distance_km: float) -> bool:
        """
        Check if sleigh can travel a given distance

        Args:
            distance_km: Distance to check

        Returns:
            bool: True if enough energy available
        """
        energy_needed = (distance_km / 100.0) * self.energy_per_100km
        return energy_needed <= self.current_energy

    def get_max_distance(self) -> float:
        """
        Get maximum distance that can be traveled with current energy

        Returns:
            float: Maximum distance in kilometers
        """
        return (self.current_energy / self.energy_per_100km) * 100.0

    def get_energy_percentage(self) -> float:
        """
        Get current energy as percentage of max

        Returns:
            float: Energy percentage (0-100)
        """
        return (self.current_energy / self.max_energy) * 100.0

    def get_current_energy(self) -> float:
        """Get current energy level"""
        return self.current_energy
