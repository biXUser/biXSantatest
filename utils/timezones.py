"""
Timezone utilities for handling delivery time windows
"""
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo


class TimeWindowChecker:
    """Check if delivery times fall within allowed time windows"""

    def __init__(self, start_time: time = time(22, 0), end_time: time = time(5, 0)):
        """
        Initialize with delivery window times (local)
        Args:
            start_time: Start of delivery window (default 22:00)
            end_time: End of delivery window (default 05:00)
        """
        self.start_time = start_time
        self.end_time = end_time

    def is_in_window(self, arrival_datetime: datetime, timezone_str: str) -> bool:
        """
        Check if arrival time is within the delivery window in local timezone

        Args:
            arrival_datetime: UTC datetime of arrival
            timezone_str: IANA timezone string (e.g., 'America/New_York')

        Returns:
            bool: True if arrival is within window
        """
        try:
            # Convert UTC to local timezone
            local_tz = ZoneInfo(timezone_str)
            local_time = arrival_datetime.astimezone(local_tz)
            arrival_time = local_time.time()

            # Handle time window that crosses midnight
            if self.start_time > self.end_time:
                # Window like 22:00 - 05:00 (crosses midnight)
                return arrival_time >= self.start_time or arrival_time <= self.end_time
            else:
                # Window like 08:00 - 18:00 (same day)
                return self.start_time <= arrival_time <= self.end_time
        except Exception as e:
            print(f"Error checking time window: {e}")
            return False

    def get_earliest_delivery_time(self, current_utc: datetime, timezone_str: str) -> datetime:
        """
        Get the earliest valid delivery time given current UTC time

        Args:
            current_utc: Current UTC datetime
            timezone_str: IANA timezone string

        Returns:
            datetime: Earliest valid delivery time in UTC
        """
        try:
            local_tz = ZoneInfo(timezone_str)
            local_time = current_utc.astimezone(local_tz)
            current_time = local_time.time()

            # Check if already in window
            if self.is_in_window(current_utc, timezone_str):
                return current_utc

            # Calculate next window start
            # Window crosses midnight (e.g., 22:00 - 05:00)
            if self.start_time > self.end_time:
                if current_time < self.end_time:
                    # We're before end time, still in window (shouldn't reach here due to is_in_window check)
                    return current_utc
                elif current_time < self.start_time:
                    # Between end and start - wait until start today
                    next_window = local_time.replace(
                        hour=self.start_time.hour,
                        minute=self.start_time.minute,
                        second=0,
                        microsecond=0
                    )
                else:
                    # After start time today - already in window (shouldn't reach here)
                    return current_utc
            else:
                # Window doesn't cross midnight
                if current_time < self.start_time:
                    # Before window today
                    next_window = local_time.replace(
                        hour=self.start_time.hour,
                        minute=self.start_time.minute,
                        second=0,
                        microsecond=0
                    )
                else:
                    # After window - next window is tomorrow
                    next_window = local_time.replace(
                        hour=self.start_time.hour,
                        minute=self.start_time.minute,
                        second=0,
                        microsecond=0
                    ) + timedelta(days=1)

            # Convert back to UTC
            return next_window.astimezone(ZoneInfo('UTC'))

        except Exception as e:
            print(f"Error calculating earliest delivery time: {e}")
            return current_utc

    def calculate_wait_time(self, arrival_utc: datetime, timezone_str: str) -> float:
        """
        Calculate wait time in minutes if arriving before window opens

        Args:
            arrival_utc: Arrival time in UTC
            timezone_str: IANA timezone string

        Returns:
            float: Wait time in minutes (0 if already in window)
        """
        if self.is_in_window(arrival_utc, timezone_str):
            return 0.0

        earliest_delivery = self.get_earliest_delivery_time(arrival_utc, timezone_str)
        wait_seconds = (earliest_delivery - arrival_utc).total_seconds()
        return max(0, wait_seconds / 60.0)
