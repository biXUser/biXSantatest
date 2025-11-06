"""
Scoring system for Santa Delivery Game
"""


class ScoreCalculator:
    """Calculate score based on delivery performance"""

    def __init__(self, settings):
        """
        Initialize score calculator

        Args:
            settings: GameSettings object with penalties and bonuses
        """
        self.settings = settings
        self.penalties = settings.penalties
        self.bonuses = settings.bonuses

    def calculate_score(self, stats: dict) -> dict:
        """
        Calculate total score based on delivery statistics

        Args:
            stats: Dictionary containing delivery statistics

        Returns:
            dict: Score breakdown with total and individual components
        """
        score_breakdown = {
            'total': 0,
            'bonuses': {},
            'penalties': {},
        }

        # Bonuses
        if stats.get('all_delivered', False):
            bonus = self.bonuses['all_delivered']
            score_breakdown['bonuses']['all_delivered'] = bonus
            score_breakdown['total'] += bonus

        if stats.get('all_timewindows_met', False):
            bonus = self.bonuses['all_timewindows_met']
            score_breakdown['bonuses']['all_timewindows_met'] = bonus
            score_breakdown['total'] += bonus

        if stats.get('no_violations', False):
            bonus = self.bonuses['no_violations']
            score_breakdown['bonuses']['no_violations'] = bonus
            score_breakdown['total'] += bonus

        # Distance bonus (per 100km saved)
        # Assume baseline is some reasonable distance
        # For simplicity, we award points based on efficiency
        total_distance_km = stats.get('total_distance_km', 0)
        distance_bonus = int(total_distance_km / 100) * self.bonuses['per_100km_saved']
        if distance_bonus > 0:
            score_breakdown['bonuses']['distance_efficiency'] = distance_bonus
            score_breakdown['total'] += distance_bonus

        # Penalties
        late_deliveries = stats.get('late_deliveries', 0)
        if late_deliveries > 0:
            penalty = late_deliveries * self.penalties['late_delivery']
            score_breakdown['penalties']['late_delivery'] = -penalty
            score_breakdown['total'] -= penalty

        capacity_violations = stats.get('capacity_violations', 0)
        if capacity_violations > 0:
            penalty = capacity_violations * self.penalties['capacity_violation']
            score_breakdown['penalties']['capacity_violation'] = -penalty
            score_breakdown['total'] -= penalty

        energy_depleted_count = stats.get('energy_depleted_count', 0)
        if energy_depleted_count > 0:
            penalty = energy_depleted_count * self.penalties['energy_depleted']
            score_breakdown['penalties']['energy_depleted'] = -penalty
            score_breakdown['total'] -= penalty

        return score_breakdown

    def format_score_report(self, score_breakdown: dict) -> str:
        """
        Format score breakdown as readable text

        Args:
            score_breakdown: Score breakdown dictionary

        Returns:
            str: Formatted score report
        """
        lines = []
        lines.append("=== SCORE BREAKDOWN ===")
        lines.append("")

        if score_breakdown['bonuses']:
            lines.append("BONUSES:")
            for key, value in score_breakdown['bonuses'].items():
                lines.append(f"  {key}: +{value}")
            lines.append("")

        if score_breakdown['penalties']:
            lines.append("PENALTIES:")
            for key, value in score_breakdown['penalties'].items():
                lines.append(f"  {key}: {value}")
            lines.append("")

        lines.append(f"TOTAL SCORE: {score_breakdown['total']}")
        lines.append("=" * 25)

        return "\n".join(lines)
