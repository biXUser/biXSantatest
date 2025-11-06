"""
Santa Delivery App - Flask Application
"""
from flask import Flask, render_template, jsonify
from utils.datamodel import load_all_data
from utils.routing import SantaRouter
from utils.scoring import ScoreCalculator

app = Flask(__name__)

# Global variables to store route data
router = None
score_breakdown = None
settings = None


def initialize_routing():
    """Initialize and calculate the delivery route"""
    global router, score_breakdown, settings

    print("Loading data...")
    settings, depot, children = load_all_data()

    print(f"Loaded {len(children)} children")
    print(f"Depot: {depot.name} at ({depot.latitude}, {depot.longitude})")

    print("\nCalculating optimal route...")
    router = SantaRouter(children, depot, settings)
    router.calculate_route()

    # Calculate score
    calculator = ScoreCalculator(settings)
    stats = router.get_statistics()
    score_breakdown = calculator.calculate_score(stats)

    print("\n" + calculator.format_score_report(score_breakdown))


@app.route('/')
def dashboard():
    """Main dashboard showing delivery statistics"""
    if router is None:
        initialize_routing()

    stats = router.get_statistics()
    trips = router.trips

    # Prepare trip summaries
    trip_summaries = []
    for trip in trips:
        trip_summaries.append({
            'trip_number': trip.trip_number,
            'stops': len(trip.stops),
            'distance_km': round(trip.total_distance + trip.return_distance, 2),
            'start_time': trip.start_time.strftime('%Y-%m-%d %H:%M:%S UTC') if trip.start_time else 'N/A',
            'end_time': trip.end_time.strftime('%Y-%m-%d %H:%M:%S UTC') if trip.end_time else 'N/A',
        })

    return render_template('index.html',
                          stats=stats,
                          score=score_breakdown,
                          trips=trip_summaries,
                          total_children=len(router.children))


@app.route('/map')
def map_view():
    """Interactive map showing delivery route"""
    if router is None:
        initialize_routing()

    return render_template('map.html')


@app.route('/api/route')
def api_route():
    """API endpoint to get route data as GeoJSON"""
    if router is None:
        initialize_routing()

    geojson = router.get_route_geojson()
    return jsonify(geojson)


@app.route('/api/stats')
def api_stats():
    """API endpoint to get delivery statistics"""
    if router is None:
        initialize_routing()

    stats = router.get_statistics()
    stats['score'] = score_breakdown

    # Add trip details
    trip_details = []
    for trip in router.trips:
        trip_details.append({
            'trip_number': trip.trip_number,
            'stops': len(trip.stops),
            'total_distance_km': round(trip.total_distance + trip.return_distance, 2),
            'deliveries': [
                {
                    'child_id': stop.child.child_id,
                    'name': stop.child.name,
                    'city': stop.child.city,
                    'in_time_window': stop.in_time_window,
                    'distance_km': round(stop.distance_from_prev, 2)
                }
                for stop in trip.stops
            ]
        })

    stats['trips'] = trip_details

    return jsonify(stats)


if __name__ == '__main__':
    print("🎅 Santa Delivery App Starting... 🎄")
    print("=" * 50)

    # Initialize routing on startup
    initialize_routing()

    print("\n" + "=" * 50)
    print("Starting web server...")
    print("Dashboard: http://127.0.0.1:5000/")
    print("Map View: http://127.0.0.1:5000/map")
    print("=" * 50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
