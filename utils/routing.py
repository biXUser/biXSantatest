"""
Routing engine for Santa's delivery route
Implements VRPTW (Vehicle Routing Problem with Time Windows) with Multi-Trip support
"""
import math
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
from zoneinfo import ZoneInfo

from utils.datamodel import Child, Depot, GameSettings
from utils.energy import EnergySystem
from utils.capacity import CapacityTracker
from utils.timezones import TimeWindowChecker


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate great circle distance between two points in kilometers

    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates

    Returns:
        float: Distance in kilometers
    """
    R = 6371.0  # Earth radius in kilometers

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


class DeliveryStop:
    """Represents a single delivery stop"""
    def __init__(self, child: Child, arrival_time: datetime, wait_time_min: float,
                 delivery_time: datetime, distance_from_prev: float, in_time_window: bool):
        self.child = child
        self.arrival_time = arrival_time  # UTC
        self.wait_time_min = wait_time_min
        self.delivery_time = delivery_time  # UTC (after waiting if needed)
        self.distance_from_prev = distance_from_prev
        self.in_time_window = in_time_window


class Trip:
    """Represents a single trip from depot and back"""
    def __init__(self, trip_number: int):
        self.trip_number = trip_number
        self.stops: List[DeliveryStop] = []
        self.start_time: datetime = None
        self.end_time: datetime = None
        self.total_distance: float = 0.0
        self.return_distance: float = 0.0

    def add_stop(self, stop: DeliveryStop):
        self.stops.append(stop)
        self.total_distance += stop.distance_from_prev


class SantaRouter:
    """Main routing engine for Santa's delivery optimization"""

    def __init__(self, children: List[Child], depot: Depot, settings: GameSettings):
        self.children = children
        self.depot = depot
        self.settings = settings

        # Initialize systems
        self.energy = EnergySystem(settings.energy_max, settings.energy_per_100km)
        self.capacity = CapacityTracker(settings.max_weight_kg, settings.max_volume_l)
        self.time_checker = TimeWindowChecker()

        # Route data
        self.trips: List[Trip] = []
        self.undelivered_children: List[Child] = children.copy()
        self.current_time = datetime.now(ZoneInfo('UTC'))

        # Statistics
        self.stats = {
            'total_distance_km': 0.0,
            'total_trips': 0,
            'late_deliveries': 0,
            'capacity_violations': 0,
            'energy_depleted_count': 0,
            'children_not_delivered': 0,
            'all_delivered': False,
            'all_timewindows_met': True,
            'no_violations': True,
        }

    def calculate_route(self) -> List[Trip]:
        """
        Calculate complete delivery route using multi-trip approach

        Returns:
            List[Trip]: List of all trips
        """
        trip_number = 1

        while self.undelivered_children and trip_number <= self.settings.reload['max_trips']:
            print(f"\n=== Planning Trip {trip_number} ===")
            print(f"Remaining children: {len(self.undelivered_children)}")

            trip = self._plan_single_trip(trip_number)

            if not trip.stops:
                print("Warning: No children could be added to trip. Breaking.")
                break

            self.trips.append(trip)
            trip_number += 1

            # Reload at depot
            if self.undelivered_children:
                print(f"Returning to depot for reload...")
                self._reload_at_depot()

        # Final statistics
        self.stats['total_trips'] = len(self.trips)
        self.stats['children_not_delivered'] = len(self.undelivered_children)
        self.stats['all_delivered'] = len(self.undelivered_children) == 0
        self.stats['no_violations'] = (
            self.stats['capacity_violations'] == 0 and
            self.stats['energy_depleted_count'] == 0
        )
        self.stats['all_timewindows_met'] = self.stats['late_deliveries'] == 0

        print(f"\n=== Route Calculation Complete ===")
        print(f"Total trips: {self.stats['total_trips']}")
        print(f"Total distance: {self.stats['total_distance_km']:.2f} km")
        print(f"Children delivered: {len(self.children) - len(self.undelivered_children)}")
        print(f"Children remaining: {len(self.undelivered_children)}")

        return self.trips

    def _plan_single_trip(self, trip_number: int) -> Trip:
        """
        Plan a single trip using nearest neighbor heuristic with constraints

        Args:
            trip_number: Current trip number

        Returns:
            Trip: Planned trip
        """
        trip = Trip(trip_number)
        trip.start_time = self.current_time

        current_lat = self.depot.latitude
        current_lon = self.depot.longitude

        # Load children at depot first (greedy by proximity)
        # Filter only children with valid coordinates
        children_with_coords = [c for c in self.undelivered_children if c.has_coordinates()]

        to_deliver = []
        for child in sorted(children_with_coords,
                           key=lambda c: haversine_distance(self.depot.latitude, self.depot.longitude,
                                                           c.latitude, c.longitude)):
            if self.capacity.can_add_child(child):
                self.capacity.add_child(child)
                to_deliver.append(child)

        if not to_deliver:
            return trip

        # Now deliver them using nearest neighbor
        while to_deliver:
            # Find nearest child to deliver
            best_child = None
            best_distance = float('inf')

            for child in to_deliver:
                distance = haversine_distance(current_lat, current_lon,
                                             child.latitude, child.longitude)

                # Check energy - only need to reach the child
                if not self.energy.can_travel(distance):
                    continue

                if distance < best_distance:
                    best_distance = distance
                    best_child = child

            # No more children can be reached with current energy
            if best_child is None:
                # Return remaining children to undelivered list
                for child in to_deliver:
                    self.capacity.remove_child(child)
                break

            # Calculate arrival time
            travel_time_hours = best_distance / self.settings.sleigh_speed_kmh
            travel_time_minutes = travel_time_hours * 60
            arrival_time = self.current_time + timedelta(minutes=travel_time_minutes)

            # Check time window
            wait_time = self.time_checker.calculate_wait_time(arrival_time, best_child.timezone)
            in_window = self.time_checker.is_in_window(
                arrival_time + timedelta(minutes=wait_time),
                best_child.timezone
            )

            if not in_window:
                self.stats['late_deliveries'] += 1
                self.stats['all_timewindows_met'] = False

            # Create stop
            delivery_time = arrival_time + timedelta(minutes=wait_time)
            stop = DeliveryStop(
                child=best_child,
                arrival_time=arrival_time,
                wait_time_min=wait_time,
                delivery_time=delivery_time,
                distance_from_prev=best_distance,
                in_time_window=in_window
            )

            trip.add_stop(stop)

            # Update state
            self.capacity.remove_child(best_child)  # Delivered, free up capacity
            self.energy.consume(best_distance)
            self.undelivered_children.remove(best_child)
            to_deliver.remove(best_child)

            # Update current position and time
            current_lat = best_child.latitude
            current_lon = best_child.longitude
            self.current_time = delivery_time + timedelta(seconds=self.settings.turn_time_sec)

        # Return to depot
        if trip.stops:
            last_stop = trip.stops[-1]
            return_distance = haversine_distance(
                last_stop.child.latitude, last_stop.child.longitude,
                self.depot.latitude, self.depot.longitude
            )
            trip.return_distance = return_distance
            self.stats['total_distance_km'] += trip.total_distance + return_distance

            # Update time for return
            return_time_hours = return_distance / self.settings.sleigh_speed_kmh
            return_time_minutes = return_time_hours * 60
            trip.end_time = self.current_time + timedelta(minutes=return_time_minutes)
            self.current_time = trip.end_time

            # Consume energy for return
            if not self.energy.consume(return_distance):
                self.stats['energy_depleted_count'] += 1

        return trip

    def _reload_at_depot(self):
        """Reload at depot - reset capacity and energy, add reload time"""
        self.capacity.reset()
        self.energy.reset()
        reload_time_min = self.settings.reload['time_min']
        self.current_time += timedelta(minutes=reload_time_min)
        print(f"Reloaded at depot. Next departure: {self.current_time}")

    def get_statistics(self) -> Dict:
        """Get delivery statistics"""
        return self.stats

    def get_route_geojson(self) -> Dict:
        """
        Generate GeoJSON representation of the route for mapping

        Returns:
            Dict: GeoJSON FeatureCollection
        """
        features = []

        for trip in self.trips:
            # Add depot start marker
            features.append({
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [self.depot.longitude, self.depot.latitude]
                },
                'properties': {
                    'type': 'depot',
                    'name': self.depot.name,
                    'trip': trip.trip_number
                }
            })

            prev_lat = self.depot.latitude
            prev_lon = self.depot.longitude

            # Add stops
            for idx, stop in enumerate(trip.stops):
                child = stop.child

                # Add delivery marker
                features.append({
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [child.longitude, child.latitude]
                    },
                    'properties': {
                        'type': 'delivery',
                        'child_id': child.child_id,
                        'name': child.name,
                        'city': child.city,
                        'country': child.country,
                        'nice': child.nice,
                        'in_time_window': stop.in_time_window,
                        'trip': trip.trip_number,
                        'stop_number': idx + 1,
                        'arrival_time': stop.arrival_time.isoformat(),
                        'delivery_time': stop.delivery_time.isoformat(),
                        'wait_time_min': round(stop.wait_time_min, 2)
                    }
                })

                # Add route line
                features.append({
                    'type': 'Feature',
                    'geometry': {
                        'type': 'LineString',
                        'coordinates': [[prev_lon, prev_lat], [child.longitude, child.latitude]]
                    },
                    'properties': {
                        'type': 'route',
                        'trip': trip.trip_number,
                        'distance_km': round(stop.distance_from_prev, 2)
                    }
                })

                prev_lat = child.latitude
                prev_lon = child.longitude

            # Add return to depot line
            if trip.stops:
                features.append({
                    'type': 'Feature',
                    'geometry': {
                        'type': 'LineString',
                        'coordinates': [[prev_lon, prev_lat],
                                      [self.depot.longitude, self.depot.latitude]]
                    },
                    'properties': {
                        'type': 'return',
                        'trip': trip.trip_number,
                        'distance_km': round(trip.return_distance, 2)
                    }
                })

        return {
            'type': 'FeatureCollection',
            'features': features
        }
