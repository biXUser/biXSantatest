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

        NEW SCORE SYSTEM:
        Bonuses:
        - +150 all delivered
        - +40 no time violations
        - +20 no capacity violations
        - +20 optimal trips (< 250)
        - +10 no energy crashes

        Penalties:
        - -40 per time violation
        - -20 per capacity violation
        - -10 per energy depletion
        - -100 per undelivered child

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

        if stats.get('capacity_violations', 0) == 0:
            bonus = self.bonuses['no_capacity_violations']
            score_breakdown['bonuses']['no_capacity_violations'] = bonus
            score_breakdown['total'] += bonus

        # Optimal trips bonus
        total_trips = stats.get('total_trips', 0)
        optimal_threshold = self.settings.optimal_trips_threshold
        if total_trips > 0 and total_trips < optimal_threshold:
            bonus = self.bonuses['optimal_trips']
            score_breakdown['bonuses']['optimal_trips'] = bonus
            score_breakdown['total'] += bonus

        # No energy crashes bonus
        if stats.get('energy_depleted_count', 0) == 0:
            bonus = self.bonuses['no_energy_crashes']
            score_breakdown['bonuses']['no_energy_crashes'] = bonus
            score_breakdown['total'] += bonus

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

        # Undelivered children penalty
        children_not_delivered = stats.get('children_not_delivered', 0)
        if children_not_delivered > 0:
            penalty = children_not_delivered * self.penalties['child_not_delivered']
            score_breakdown['penalties']['children_not_delivered'] = -penalty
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
