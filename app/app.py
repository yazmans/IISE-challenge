"""
Fleet Fuel Optimization System - Main Flask Application

Backend choice: Flask
Justification: Flask is lightweight, perfect for integrating with existing
Python ML models (model_loader.py). It provides excellent Jinja2 templating,
minimal boilerplate, and seamless pandas/sklearn integration. FastAPI would be
overkill for this hackathon demo with traditional server-side rendering.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from datetime import datetime, timedelta
import sys
import os
import json

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our modules
try:
    from app.database import Database
    from app import config
except ImportError:
    from database import Database
    import config

from model_loader import (
    predict_fuel,
    predict_ideal_baseline,
    assign_drivers,
    calculate_points,
    get_driver_league,
    get_gold_schedule_options,
    get_frequent_drivers,
    verify_models
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'hackathon-2026-fuel-optimizer'  # For flash messages

# Initialize database
db = Database()

# Initialize on first import (Flask 3.0 compatible)
def startup():
    """Initialize database and verify models on startup"""
    print("\n" + "=" * 70)
    print("FLEET FUEL OPTIMIZATION SYSTEM - STARTING UP")
    print("=" * 70)

    # Verify ML models
    try:
        verify_models()
    except Exception as e:
        print(f"Warning: Model verification failed: {e}")

    # Initialize database
    db.init_db()
    db.seed_data()

    print("=" * 70)
    print("✓ System ready!")
    print("=" * 70 + "\n")

# Run startup once
try:
    startup()
except Exception as e:
    print(f"Startup warning: {e}")

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Redirect to dashboard"""
    return redirect(url_for('dashboard'))

# ----------------------------------------------------------------------------
# PAGE 1: ASSIGNMENT & REWARDS
# ----------------------------------------------------------------------------

@app.route('/assignment', methods=['GET', 'POST'])
def assignment():
    """Operator Assignment & Rewards page"""

    results = None
    leaderboard = None
    gold_drivers = []

    # Initialize form values (will be used to preserve form state)
    form_values = {
        'km': config.DEFAULT_TRIP['km'],
        'peso': config.DEFAULT_TRIP['peso'],
        'velocidad': config.DEFAULT_TRIP['velocidad_promedio'],
        'tipo_motor': config.MOTOR_TYPES[1],
        'bloque_horario': config.SHIFTS['time_blocks'][0]
    }

    if request.method == 'POST':
        # Get form data
        km = float(request.form.get('km', config.DEFAULT_TRIP['km']))
        peso = float(request.form.get('peso', config.DEFAULT_TRIP['peso']))
        velocidad = float(request.form.get('velocidad', config.DEFAULT_TRIP['velocidad_promedio']))
        tipo_motor = request.form.get('tipo_motor', config.MOTOR_TYPES[1])
        bloque_horario = request.form.get('bloque_horario', config.SHIFTS['time_blocks'][0])

        # Update form_values to preserve submitted values
        form_values = {
            'km': km,
            'peso': peso,
            'velocidad': velocidad,
            'tipo_motor': tipo_motor,
            'bloque_horario': bloque_horario
        }

        # Get all available drivers
        all_drivers = db.get_all_drivers()
        driver_names = [d['nombre'] for d in all_drivers]

        # Calculate predictions for each driver
        predictions = []
        for driver_name in driver_names[:10]:  # Top 10 for display
            features = {
                "km": km,
                "peso": peso,
                "Velocidad_Promedio_kmh": velocidad,
                "Operador_Agrupado": driver_name,
                "Tipo_Motor": tipo_motor,
                "Bloque_Horario": bloque_horario
            }

            predicted_fuel = predict_fuel(features)

            # Calculate ideal baseline (without driver influence)
            ideal_fuel = predict_ideal_baseline({
                "km": km,
                "peso": peso,
                "Velocidad_Promedio_kmh": velocidad,
                "Tipo_Motor": tipo_motor,
                "Bloque_Horario": bloque_horario
            })

            # Calculate potential savings
            savings = ideal_fuel - predicted_fuel
            points = calculate_points(predicted_fuel, ideal_fuel)

            # Get driver info
            driver = db.get_driver_by_name(driver_name)

            predictions.append({
                'driver_name': driver_name,
                'predicted_fuel': round(predicted_fuel, 2),
                'ideal_fuel': round(ideal_fuel, 2),
                'savings': round(savings, 2),
                'points': points,
                'league': driver['league'] if driver else 'Bronce',
                'current_points': driver['total_points'] if driver else 0
            })

        # Sort by predicted fuel (ascending = most efficient)
        predictions.sort(key=lambda x: x['predicted_fuel'])

        # Add rank
        for idx, pred in enumerate(predictions, 1):
            pred['rank'] = idx

        results = predictions

    # Get leaderboard for sidebar
    all_drivers = db.get_all_drivers()

    # Calculate leagues
    all_points = [d['total_points'] for d in all_drivers]
    for driver in all_drivers:
        driver['league'] = get_driver_league(driver['total_points'], all_points)

    # Sort by points
    all_drivers.sort(key=lambda x: x['total_points'], reverse=True)
    leaderboard = all_drivers[:15]

    # Get Gold League drivers with schedule options
    gold_drivers = [d for d in all_drivers if d['league'] == 'Oro']
    for driver in gold_drivers:
        driver['schedule_options'] = get_gold_schedule_options(
            driver['nombre'],
            config.SHIFTS['time_blocks']
        )

    return render_template('assignment.html',
                         config=config,
                         results=results,
                         leaderboard=leaderboard,
                         gold_drivers=gold_drivers,
                         form_values=form_values)

# ----------------------------------------------------------------------------
# PAGE 2: VEHICLE INSPECTIONS
# ----------------------------------------------------------------------------

@app.route('/inspections', methods=['GET', 'POST'])
def inspections():
    """Vehicle Inspection Log page"""

    if request.method == 'POST':
        # Get form data
        inspection_data = {
            'driver_name': request.form.get('driver_name'),
            'truck_id': request.form.get('truck_id'),
            'fecha': request.form.get('fecha'),
            'hora': request.form.get('hora'),
            'tipo': request.form.get('tipo'),
            'llantas_eje1': request.form.get('llantas_eje1'),
            'llantas_eje2': request.form.get('llantas_eje2'),
            'llantas_eje3': request.form.get('llantas_eje3'),
            'llantas_eje4': request.form.get('llantas_eje4'),
            'llanta_refaccion': 'llanta_refaccion' in request.form,
            'triangulos': 'triangulos' in request.form,
            'extintor': 'extintor' in request.form,
            'botiquin': 'botiquin' in request.form,
            'gato': 'gato' in request.form,
            'herramientas': 'herramientas' in request.form,
            'cables': 'cables' in request.form,
            'ultimo_cambio_aceite': request.form.get('ultimo_cambio_aceite'),
            'condicion_frenos': request.form.get('condicion_frenos'),
            'condicion_luces': request.form.get('condicion_luces'),
            'observaciones_motor': request.form.get('observaciones_motor'),
            'observaciones_generales': request.form.get('observaciones_generales'),
            'foto_filename': None  # TODO: Handle file upload
        }

        # Determine status
        if (inspection_data['condicion_frenos'] == 'Requiere Atención' or
            inspection_data['condicion_luces'] == 'Problemas Detectados'):
            inspection_data['status'] = 'Requiere Atención'
        elif any([
            inspection_data['llantas_eje1'] == 'Requiere Reemplazo',
            inspection_data['llantas_eje2'] == 'Requiere Reemplazo',
            inspection_data['llantas_eje3'] == 'Requiere Reemplazo',
            inspection_data['llantas_eje4'] == 'Requiere Reemplazo'
        ]):
            inspection_data['status'] = 'Crítico'
        else:
            inspection_data['status'] = 'Bueno'

        # Save to database
        db.add_inspection(inspection_data)
        flash('Inspección registrada exitosamente', 'success')
        return redirect(url_for('inspections'))

    # Get recent inspections
    recent = db.get_recent_inspections(limit=config.INSPECTIONS_PER_PAGE)

    # Get all drivers for dropdown
    drivers = db.get_all_drivers()

    return render_template('inspections.html',
                         config=config,
                         recent_inspections=recent,
                         drivers=drivers)

# ----------------------------------------------------------------------------
# PAGE 3: DASHBOARD
# ----------------------------------------------------------------------------

@app.route('/dashboard')
def dashboard():
    """Executive Dashboard page"""

    # Get all data
    all_drivers = db.get_all_drivers()
    all_trips = db.get_recent_trips(limit=100)
    all_inspections = db.get_recent_inspections(limit=100)

    # Calculate KPIs
    # 1. Estimated monthly fuel savings
    total_savings_liters = sum([
        (trip['litros_ideal'] - trip['litros_predicho'])
        for trip in all_trips
        if trip['litros_ideal'] and trip['litros_predicho']
    ])
    total_savings_cost = total_savings_liters * config.FUEL_PRICE_MXN

    # 2. Fleet average fuel efficiency (L/100km)
    total_km = sum([trip['km'] for trip in all_trips])
    total_liters = sum([trip['litros_real'] for trip in all_trips if trip['litros_real']])
    fleet_efficiency = (total_liters / total_km * 100) if total_km > 0 else 0

    # 3. Gold League drivers count
    all_points = [d['total_points'] for d in all_drivers]
    gold_count = sum([
        1 for d in all_drivers
        if get_driver_league(d['total_points'], all_points) == 'Oro'
    ])

    # 4. Inspections this month
    now = datetime.now()
    month_start = datetime(now.year, now.month, 1)
    inspections_this_month = len([
        i for i in all_inspections
        if datetime.strptime(i['fecha'], '%Y-%m-%d') >= month_start
    ])

    kpis = {
        'savings_liters': round(total_savings_liters, 1),
        'savings_cost': round(total_savings_cost, 2),
        'fleet_efficiency': round(fleet_efficiency, 2),
        'gold_drivers': gold_count,
        'inspections_month': inspections_this_month
    }

    # Prepare chart data
    # Top 10 drivers by efficiency
    top_drivers = sorted(all_drivers, key=lambda x: x['avg_fuel_efficiency'])[:config.TOP_DRIVERS_COUNT]

    # League distribution
    league_dist = {'Oro': 0, 'Plata': 0, 'Bronce': 0}
    for driver in all_drivers:
        league = get_driver_league(driver['total_points'], all_points)
        league_dist[league] += 1

    # Inspection status
    inspection_status = {'Bueno': 0, 'Requiere Atención': 0, 'Crítico': 0}
    for inspection in all_inspections:
        status = inspection.get('status', 'Bueno')
        inspection_status[status] = inspection_status.get(status, 0) + 1

    # Recent activity
    recent_trips = all_trips[:config.DASHBOARD_RECENT_ACTIVITIES]
    recent_inspections_flagged = [
        i for i in all_inspections
        if i.get('status') in ['Requiere Atención', 'Crítico']
    ][:config.DASHBOARD_RECENT_ACTIVITIES]

    return render_template('dashboard.html',
                         config=config,
                         kpis=kpis,
                         top_drivers=top_drivers,
                         leaderboard=sorted(all_drivers, key=lambda x: x['total_points'], reverse=True)[:15],
                         league_dist=league_dist,
                         inspection_status=inspection_status,
                         recent_trips=recent_trips,
                         recent_inspections=recent_inspections_flagged)

# ----------------------------------------------------------------------------
# API ENDPOINTS
# ----------------------------------------------------------------------------

@app.route('/api/data')
def api_data():
    """JSON endpoint for dashboard metrics (for AJAX refresh)"""

    all_drivers = db.get_all_drivers()
    all_trips = db.get_recent_trips(limit=100)
    all_inspections = db.get_recent_inspections(limit=100)

    # Calculate same metrics as dashboard
    total_savings_liters = sum([
        (trip['litros_ideal'] - trip['litros_predicho'])
        for trip in all_trips
        if trip['litros_ideal'] and trip['litros_predicho']
    ])

    total_km = sum([trip['km'] for trip in all_trips])
    total_liters = sum([trip['litros_real'] for trip in all_trips if trip['litros_real']])
    fleet_efficiency = (total_liters / total_km * 100) if total_km > 0 else 0

    all_points = [d['total_points'] for d in all_drivers]
    gold_count = sum([
        1 for d in all_drivers
        if get_driver_league(d['total_points'], all_points) == 'Oro'
    ])

    now = datetime.now()
    month_start = datetime(now.year, now.month, 1)
    inspections_this_month = len([
        i for i in all_inspections
        if datetime.strptime(i['fecha'], '%Y-%m-%d') >= month_start
    ])

    data = {
        'kpis': {
            'savings_liters': round(total_savings_liters, 1),
            'savings_cost': round(total_savings_liters * config.FUEL_PRICE_MXN, 2),
            'fleet_efficiency': round(fleet_efficiency, 2),
            'gold_drivers': gold_count,
            'inspections_month': inspections_this_month
        },
        'league_distribution': {
            'Oro': sum([1 for d in all_drivers if get_driver_league(d['total_points'], all_points) == 'Oro']),
            'Plata': sum([1 for d in all_drivers if get_driver_league(d['total_points'], all_points) == 'Plata']),
            'Bronce': sum([1 for d in all_drivers if get_driver_league(d['total_points'], all_points) == 'Bronce'])
        },
        'inspection_status': {
            'Bueno': sum([1 for i in all_inspections if i.get('status') == 'Bueno']),
            'Requiere Atención': sum([1 for i in all_inspections if i.get('status') == 'Requiere Atención']),
            'Crítico': sum([1 for i in all_inspections if i.get('status') == 'Crítico'])
        }
    }

    return jsonify(data)

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    # Run app
    print("\nStarting Fleet Fuel Optimization System...")
    print("Access at: http://localhost:5000\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
