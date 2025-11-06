"""
Capacity management system for Santa's sleigh
"""
from typing import List
from utils.datamodel import Child


class CapacityTracker:
    """Track weight and volume capacity of sleigh"""

    def __init__(self, max_weight_kg: float, max_volume_l: float):
        """
        Initialize capacity tracker

        Args:
            max_weight_kg: Maximum weight capacity in kilograms
            max_volume_l: Maximum volume capacity in liters
        """
        self.max_weight_kg = max_weight_kg
        self.max_volume_l = max_volume_l
        self.current_weight_kg = 0.0
        self.current_volume_l = 0.0
        self.loaded_children = []

    def reset(self):
        """Reset capacity to empty"""
        self.current_weight_kg = 0.0
        self.current_volume_l = 0.0
        self.loaded_children = []

    def can_add_child(self, child: Child) -> bool:
        """
        Check if a child's gift can be added without exceeding capacity

        Args:
            child: Child to check

        Returns:
            bool: True if gift fits within capacity
        """
        new_weight = self.current_weight_kg + child.total_weight_kg
        new_volume = self.current_volume_l + child.total_volume_l

        return new_weight <= self.max_weight_kg and new_volume <= self.max_volume_l

    def add_child(self, child: Child) -> bool:
        """
        Add a child's gift to the sleigh

        Args:
            child: Child to add

        Returns:
            bool: True if successfully added, False if exceeded capacity
        """
        if not self.can_add_child(child):
            return False

        self.current_weight_kg += child.total_weight_kg
        self.current_volume_l += child.total_volume_l
        self.loaded_children.append(child)
        return True

    def remove_child(self, child: Child):
        """
        Remove a child's gift from the sleigh (after delivery)

        Args:
            child: Child to remove
        """
        if child in self.loaded_children:
            self.current_weight_kg -= child.total_weight_kg
            self.current_volume_l -= child.total_volume_l
            self.loaded_children.remove(child)

    def get_weight_percentage(self) -> float:
        """
        Get current weight as percentage of max

        Returns:
            float: Weight percentage (0-100)
        """
        return (self.current_weight_kg / self.max_weight_kg) * 100.0

    def get_volume_percentage(self) -> float:
        """
        Get current volume as percentage of max

        Returns:
            float: Volume percentage (0-100)
        """
        return (self.current_volume_l / self.max_volume_l) * 100.0

    def get_remaining_weight(self) -> float:
        """Get remaining weight capacity"""
        return self.max_weight_kg - self.current_weight_kg

    def get_remaining_volume(self) -> float:
        """Get remaining volume capacity"""
        return self.max_volume_l - self.current_volume_l

    def get_loaded_count(self) -> int:
        """Get number of children's gifts currently loaded"""
        return len(self.loaded_children)

    def is_empty(self) -> bool:
        """Check if sleigh is empty"""
        return len(self.loaded_children) == 0
