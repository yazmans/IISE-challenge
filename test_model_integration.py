"""
Integration test for model_loader functions

This script demonstrates all the key functions that a Flask app would use.
Run with: python test_model_integration.py
"""

import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

from model_loader import (
    predict_fuel,
    predict_ideal_baseline,
    assign_drivers,
    calculate_points,
    get_driver_league,
    get_gold_schedule_options,
    verify_models,
    get_feature_importance,
    get_config,
    get_frequent_drivers
)

print("=" * 70)
print("MODEL LOADER INTEGRATION TEST")
print("=" * 70)

# 1. Verify all models loaded
print("\n1. Verifying model artifacts...")
verify_models()

# 2. Test basic fuel prediction
print("\n2. Testing fuel prediction...")
test_trip = {
    "km": 360.0,
    "peso": 35.0,
    "Velocidad_Promedio_kmh": 25.0,
    "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}
predicted = predict_fuel(test_trip)
print(f"   Predicted fuel: {predicted} liters")

# 3. Test ideal baseline calculation
print("\n3. Testing ideal baseline calculation...")
trip_only = {
    "km": 360.0,
    "peso": 35.0,
    "Velocidad_Promedio_kmh": 25.0,
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}
ideal = predict_ideal_baseline(trip_only)
print(f"   Ideal baseline: {ideal} liters")

# 4. Test points calculation
print("\n4. Testing points calculation...")
actual = 145.0
points = calculate_points(actual, ideal)
print(f"   Actual: {actual}L vs Ideal: {ideal}L → {points} points")

# 5. Test league classification
print("\n5. Testing league classification...")
all_points = [85, 75, 65, 20, 15, 10, 5, 0, -5, -15]
for pts in [85, 20, -5]:
    league = get_driver_league(pts, all_points)
    print(f"   {pts} points → {league} League")

# 6. Test Gold League schedule optimization
print("\n6. Testing Gold League schedule options...")
gold_driver = "SALAZAR ORTEGA EDGAR"
options = get_gold_schedule_options(gold_driver)
print(f"   Top 3 shifts for {gold_driver}:")
for opt in options:
    print(f"      {opt['rank']}. {opt['time_block']}: {opt['predicted_liters']}L")

# 7. Test driver assignment optimization
print("\n7. Testing driver assignment optimization...")
drivers = ["SALAZAR ORTEGA EDGAR", "APANECATL MORENO SAUL",
           "ARIAS MENDOZA LUIS ENRIQUE", "BELLO CORONA JUAN CARLOS"]
shift_loads = {
    "Turno_4AM": 35.5,
    "Turno_5AM": 34.2,
    "Turno_6AM": 33.8,
    "Turno_9PM": 35.0
}
assignments = assign_drivers(drivers, shift_loads)
print("   Optimized assignments:")
print(assignments.to_string(index=False))
print(f"   Total fuel: {assignments['Predicted_Liters'].sum():.2f} liters")

# 8. Test configuration access
print("\n8. Testing configuration access...")
config = get_config()
print(f"   Points for saving >2L: {config['points_rules']['saved_more_than_2L']}")
print(f"   Gold League threshold: Top {int(config['leagues']['gold_pct']*100)}%")
print(f"   Minimum rest hours: {config['constraints']['min_rest_hours']}")

# 9. Test frequent drivers list
print("\n9. Testing frequent drivers list...")
freq_drivers = get_frequent_drivers()
print(f"   Found {len(freq_drivers)} frequent drivers")
print(f"   Examples: {', '.join(freq_drivers[:3])}")

# 10. Test feature importance
print("\n10. Testing feature importance...")
importance = get_feature_importance()
print("   Top 5 most important features:")
for idx, row in importance.head(5).iterrows():
    print(f"      {row['feature']}: {row['importance']:.4f}")

print("\n" + "=" * 70)
print("✅ ALL INTEGRATION TESTS PASSED")
print("=" * 70)
print("\nThe Flask app can now import and use these functions:")
print("  - predict_fuel(): Real-time fuel predictions")
print("  - assign_drivers(): Optimize shift assignments")
print("  - calculate_points(): Reward system logic")
print("  - get_driver_league(): League classification")
print("  - get_gold_schedule_options(): Premium driver benefits")
print("=" * 70)
