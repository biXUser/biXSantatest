"""
Quick test of the Santa Delivery App with fewer children for demonstration
"""
from flask import Flask, render_template, jsonify
from utils.datamodel import load_all_data
from utils.routing import SantaRouter
from utils.scoring import ScoreCalculator

app = Flask(__name__)

# Global variables
router = None
score_breakdown = None
settings = None


def initialize_routing():
    """Initialize with first 100 children for quick demo"""
    global router, score_breakdown, settings

    print("Loading data...")
    settings, depot, children = load_all_data()

    # Use first 100 children for demo
    test_children = children[:100]
    print(f"Testing with {len(test_children)} children")

    print("\nCalculating route...")
    router = SantaRouter(test_children, depot, settings)
    router.calculate_route()

    # Calculate score
    calculator = ScoreCalculator(settings)
    stats = router.get_statistics()
    score_breakdown = calculator.calculate_score(stats)

    print("\n" + calculator.format_score_report(score_breakdown))


@app.route('/')
def dashboard():
    if router is None:
        initialize_routing()

    stats = router.get_statistics()
    trips = router.trips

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
    if router is None:
        initialize_routing()
    return render_template('map.html')


@app.route('/api/route')
def api_route():
    if router is None:
        initialize_routing()
    geojson = router.get_route_geojson()
    return jsonify(geojson)


@app.route('/api/stats')
def api_stats():
    if router is None:
        initialize_routing()
    stats = router.get_statistics()
    stats['score'] = score_breakdown
    return jsonify(stats)


if __name__ == '__main__':
    print("🎅 Santa Delivery App (Test with 100 children) 🎄")
    initialize_routing()
    print("\nStarting server at http://127.0.0.1:5000")
    print("Press Ctrl+C to stop")
    app.run(debug=False, host='0.0.0.0', port=5000)
