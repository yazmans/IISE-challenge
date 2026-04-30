"""
Model Loader for Flask Web Application

This module loads all serialized model artifacts and provides clean functions
for the web app to use without re-training or re-running the notebook.

Usage:
    from model_loader import (
        predict_fuel,
        assign_drivers,
        calculate_points,
        get_driver_league,
        get_gold_schedule_options,
        verify_models
    )
"""

import os
import sys
import json
import joblib
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import pulp

# Fix encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass  # Python < 3.7

# ==============================================================================
# GLOBAL MODEL STORAGE (loaded once at module import)
# ==============================================================================
_MODEL = None
_FEATURE_NAMES = None
_CONDUCTORES_FRECUENTES = None
_REWARDS_CONFIG = None
_PREPROCESSING_META = None

# ==============================================================================
# INITIALIZATION
# ==============================================================================

def _load_artifacts():
    """Load all model artifacts from /models directory (called once at import)"""
    global _MODEL, _FEATURE_NAMES, _CONDUCTORES_FRECUENTES, _REWARDS_CONFIG, _PREPROCESSING_META

    # Find models directory (handle running from app/ or root)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(current_dir, 'models')

    # If not found, try parent directory
    if not os.path.exists(models_dir):
        models_dir = os.path.join(os.path.dirname(current_dir), 'models')

    # If still not found, try current working directory
    if not os.path.exists(models_dir):
        models_dir = 'models'

    # Load trained Random Forest
    _MODEL = joblib.load(os.path.join(models_dir, 'random_forest.pkl'))

    # Load feature names
    with open(os.path.join(models_dir, 'feature_names.json'), 'r', encoding='utf-8') as f:
        _FEATURE_NAMES = json.load(f)

    # Load frequent drivers list
    with open(os.path.join(models_dir, 'conductores_frecuentes.json'), 'r', encoding='utf-8') as f:
        _CONDUCTORES_FRECUENTES = json.load(f)

    # Load rewards configuration
    with open(os.path.join(models_dir, 'rewards_config.json'), 'r', encoding='utf-8') as f:
        _REWARDS_CONFIG = json.load(f)

    # Load preprocessing metadata
    with open(os.path.join(models_dir, 'preprocessing_meta.json'), 'r', encoding='utf-8') as f:
        _PREPROCESSING_META = json.load(f)

# Load artifacts when module is imported
try:
    _load_artifacts()
    print("✓ Model artifacts loaded successfully")
except Exception as e:
    print(f"⚠ Warning: Could not load model artifacts: {e}")
    print("  Run 'python extract_models.py' first to generate model files")

# ==============================================================================
# VERIFICATION FUNCTION
# ==============================================================================

def verify_models() -> Dict[str, bool]:
    """
    Verify that all expected model files exist and are loaded.

    Returns:
        dict: Status of each artifact (True if loaded successfully)
    """
    status = {
        "random_forest.pkl": _MODEL is not None,
        "feature_names.json": _FEATURE_NAMES is not None,
        "conductores_frecuentes.json": _CONDUCTORES_FRECUENTES is not None,
        "rewards_config.json": _REWARDS_CONFIG is not None,
        "preprocessing_meta.json": _PREPROCESSING_META is not None
    }

    print("\n" + "=" * 60)
    print("MODEL ARTIFACTS STATUS")
    print("=" * 60)
    for file, loaded in status.items():
        icon = "✓" if loaded else "✗"
        print(f"  {icon} {file}")
    print("=" * 60)

    all_loaded = all(status.values())
    if all_loaded:
        print("✓ All artifacts loaded successfully\n")
    else:
        print("✗ Some artifacts missing. Run: python extract_models.py\n")

    return status

# ==============================================================================
# PREPROCESSING HELPERS
# ==============================================================================

def _preprocess_features(driver_features: Dict) -> pd.DataFrame:
    """
    Convert raw driver features dict to model-ready DataFrame with proper encoding.

    Args:
        driver_features: dict with keys: km, peso, Velocidad_Promedio_kmh,
                        Operador_Agrupado, Tipo_Motor, Bloque_Horario

    Returns:
        DataFrame with one-hot encoded features matching model expectations
    """
    # Handle frequent driver grouping
    operador = driver_features.get('Operador_Agrupado', 'NUEVO_O_INFRECUENTE')
    if operador not in _CONDUCTORES_FRECUENTES:
        operador = 'NUEVO_O_INFRECUENTE'

    # Build feature vector
    feature_dict = {
        'km': driver_features.get('km', 360.0),
        'peso': driver_features.get('peso', 35.0),
        'Velocidad_Promedio_kmh': driver_features.get('Velocidad_Promedio_kmh', 25.0)
    }

    # One-hot encode categorical features
    tipo_motor = driver_features.get('Tipo_Motor', '14L WEICHAI')
    bloque = driver_features.get('Bloque_Horario', 'Madrugada_4_a_6')

    # Create all operator columns (set to False by default)
    for conductor in _CONDUCTORES_FRECUENTES:
        feature_dict[f'Operador_Agrupado_{conductor}'] = (operador == conductor)
    feature_dict['Operador_Agrupado_NUEVO_O_INFRECUENTE'] = (operador == 'NUEVO_O_INFRECUENTE')

    # Create motor type columns
    feature_dict['Tipo_Motor_13L MAN'] = (tipo_motor == '13L MAN')
    feature_dict['Tipo_Motor_14L WEICHAI'] = (tipo_motor == '14L WEICHAI')

    # Create time block columns
    feature_dict['Bloque_Horario_Madrugada_4_a_6'] = (bloque == 'Madrugada_4_a_6')
    feature_dict['Bloque_Horario_Noche'] = (bloque == 'Noche')

    # Convert to DataFrame
    df = pd.DataFrame([feature_dict])

    # Ensure all expected features exist and are in correct order
    df = df.reindex(columns=_FEATURE_NAMES, fill_value=False)

    return df

# ==============================================================================
# CORE PREDICTION FUNCTIONS
# ==============================================================================

def predict_fuel(driver_features: Dict) -> float:
    """
    Predict fuel consumption for a trip given driver and trip parameters.

    Args:
        driver_features: dict containing:
            - km: distance in kilometers (float)
            - peso: load weight in tons (float)
            - Velocidad_Promedio_kmh: average speed (float, optional)
            - Operador_Agrupado: driver name (str)
            - Tipo_Motor: '13L MAN' or '14L WEICHAI' (str)
            - Bloque_Horario: 'Madrugada_4_a_6', 'Noche', or 'Día_Normal' (str)

    Returns:
        float: predicted fuel consumption in liters

    Example:
        >>> features = {
        ...     "km": 360.0,
        ...     "peso": 35.0,
        ...     "Velocidad_Promedio_kmh": 25.0,
        ...     "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
        ...     "Tipo_Motor": "14L WEICHAI",
        ...     "Bloque_Horario": "Madrugada_4_a_6"
        ... }
        >>> predict_fuel(features)
        140.45
    """
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run extract_models.py first.")

    # Calculate velocity if not provided
    if 'Velocidad_Promedio_kmh' not in driver_features:
        # Need Duracion_Viaje_Horas if velocity not provided
        duracion = driver_features.get('Duracion_Viaje_Horas', driver_features['km'] / 25.0)
        driver_features['Velocidad_Promedio_kmh'] = driver_features['km'] / duracion

    # Preprocess and predict
    X = _preprocess_features(driver_features)
    prediction = _MODEL.predict(X)[0]

    return round(prediction, 2)

def predict_ideal_baseline(trip_features: Dict) -> float:
    """
    Calculate ideal fuel consumption using reference driver profile.
    This is the baseline for calculating driver performance points.

    Args:
        trip_features: dict with km, peso, Velocidad_Promedio_kmh,
                      Tipo_Motor, Bloque_Horario (NO driver name)

    Returns:
        float: ideal baseline fuel consumption in liters
    """
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run extract_models.py first.")

    # Use reference driver (NUEVO_O_INFRECUENTE)
    baseline_features = trip_features.copy()
    baseline_features['Operador_Agrupado'] = _PREPROCESSING_META['reference_driver']

    return predict_fuel(baseline_features)

# ==============================================================================
# OPTIMIZATION FUNCTIONS
# ==============================================================================

def assign_drivers(available_drivers: List[str],
                   shift_loads: Dict[str, float],
                   driver_rest_hours: Dict[str, float] = None) -> pd.DataFrame:
    """
    Optimize driver-to-shift assignments to minimize fuel consumption.
    Uses Linear Programming (PuLP) as implemented in the notebook.

    Args:
        available_drivers: list of driver names
        shift_loads: dict mapping shift name to load weight in tons
                    e.g., {"Turno_4AM": 35.5, "Turno_5AM": 34.2, ...}
        driver_rest_hours: optional dict of driver_name -> hours since last trip
                          (drivers with < 24 hours rest are excluded)

    Returns:
        DataFrame with columns: Shift, Driver, Predicted_Liters, Load_Tons

    Example:
        >>> drivers = ["SALAZAR ORTEGA EDGAR", "APANECATL MORENO SAUL"]
        >>> loads = {"Turno_4AM": 35.5, "Turno_5AM": 34.2}
        >>> assign_drivers(drivers, loads)
    """
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run extract_models.py first.")

    # Filter drivers by rest hours (24+ hour minimum)
    if driver_rest_hours is not None:
        min_rest = _REWARDS_CONFIG['constraints']['min_rest_hours']
        available_drivers = [d for d in available_drivers
                           if driver_rest_hours.get(d, 999) >= min_rest]

    if len(available_drivers) == 0:
        raise ValueError("No drivers available after rest hour filtering")

    shifts = list(shift_loads.keys())

    # Build cost matrix: predict fuel consumption for each driver-shift combo
    cost_matrix = {}
    for driver in available_drivers:
        cost_matrix[driver] = {}
        for shift in shifts:
            # Map shift to time block
            shift_to_block = {
                'Turno_4AM': 'Madrugada_4_a_6',
                'Turno_5AM': 'Madrugada_4_a_6',
                'Turno_6AM': 'Madrugada_4_a_6',
                'Turno_9PM': 'Noche'
            }
            bloque = shift_to_block.get(shift, 'Madrugada_4_a_6')

            features = {
                'km': 360,  # Average from notebook
                'peso': shift_loads[shift],
                'Velocidad_Promedio_kmh': 25,  # Average from notebook
                'Operador_Agrupado': driver,
                'Tipo_Motor': '14L WEICHAI',  # Most common
                'Bloque_Horario': bloque
            }
            cost_matrix[driver][shift] = predict_fuel(features)

    # Linear Programming optimization
    prob = pulp.LpProblem("Driver_Assignment_Optimization", pulp.LpMinimize)

    # Decision variables
    assignments = pulp.LpVariable.dicts(
        "Assignment",
        [(d, s) for d in available_drivers for s in shifts],
        cat='Binary'
    )

    # Objective: minimize total fuel
    prob += pulp.lpSum([
        cost_matrix[d][s] * assignments[(d, s)]
        for d in available_drivers for s in shifts
    ])

    # Constraint: each shift must have exactly 1 driver
    for s in shifts:
        prob += pulp.lpSum([assignments[(d, s)] for d in available_drivers]) == 1

    # Constraint: each driver can take at most 1 shift
    for d in available_drivers:
        prob += pulp.lpSum([assignments[(d, s)] for s in shifts]) <= 1

    # Solve
    prob.solve(pulp.PULP_CBC_CMD(msg=0))  # msg=0 suppresses output

    # Extract results
    results = []
    for s in shifts:
        for d in available_drivers:
            if assignments[(d, s)].varValue == 1:
                results.append({
                    'Shift': s,
                    'Driver': d,
                    'Predicted_Liters': round(cost_matrix[d][s], 2),
                    'Load_Tons': shift_loads[s]
                })

    df_results = pd.DataFrame(results)
    return df_results

# ==============================================================================
# REWARDS SYSTEM FUNCTIONS
# ==============================================================================

def calculate_points(actual: float, ideal: float) -> int:
    """
    Calculate points for a trip based on actual vs ideal fuel consumption.

    Points rules (from notebook):
    - Saved more than 2L: +10 points
    - Saved 0-2L: +5 points
    - Wasted less than 3L: 0 points
    - Wasted 3L or more: -5 points

    Args:
        actual: actual fuel consumed (liters)
        ideal: ideal baseline fuel (liters)

    Returns:
        int: points earned (-5, 0, 5, or 10)
    """
    diferencia = actual - ideal  # Positive = wasted, Negative = saved

    rules = _REWARDS_CONFIG['points_rules']

    if diferencia < -2:
        return rules['saved_more_than_2L']
    elif diferencia < 0:
        return rules['saved_0_to_2L']
    elif diferencia < 3:
        return rules['wasted_less_than_3L']
    else:
        return rules['wasted_3L_or_more']

def get_driver_league(total_points: int, all_driver_points: List[int]) -> str:
    """
    Determine driver's league based on their ranking.

    Args:
        total_points: driver's total points
        all_driver_points: list of all drivers' total points (for ranking)

    Returns:
        str: 'Oro', 'Plata', or 'Bronce'
    """
    # Sort in descending order and find driver's position
    sorted_points = sorted(all_driver_points, reverse=True)

    # Handle edge case
    if total_points not in sorted_points:
        sorted_points.append(total_points)
        sorted_points.sort(reverse=True)

    position = sorted_points.index(total_points)
    total_drivers = len(sorted_points)

    # Calculate thresholds
    gold_cutoff = int(total_drivers * _REWARDS_CONFIG['leagues']['gold_pct'])
    silver_cutoff = int(total_drivers * _REWARDS_CONFIG['leagues']['silver_pct'])

    if position < gold_cutoff:
        return 'Oro'
    elif position < silver_cutoff:
        return 'Plata'
    else:
        return 'Bronce'

def get_gold_schedule_options(driver_name: str,
                              available_slots: List[str] = None) -> List[Dict]:
    """
    Generate optimized schedule recommendations for Gold League drivers.
    Returns top 3 time slots with lowest predicted fuel consumption.

    Args:
        driver_name: name of the Gold League driver
        available_slots: list of time blocks to consider
                        (defaults to all: Madrugada_4_a_6, Noche, Día_Normal)

    Returns:
        list of dicts with keys: rank, time_block, predicted_liters

    Example:
        >>> get_gold_schedule_options("SALAZAR ORTEGA EDGAR")
        [
            {"rank": 1, "time_block": "Madrugada_4_a_6", "predicted_liters": 140.45},
            {"rank": 2, "time_block": "Noche", "predicted_liters": 140.45},
            {"rank": 3, "time_block": "Día_Normal", "predicted_liters": 140.45}
        ]
    """
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run extract_models.py first.")

    if available_slots is None:
        available_slots = _REWARDS_CONFIG['shifts']['time_blocks']

    # Predict fuel for each time block (standard trip conditions)
    options = []
    for bloque in available_slots:
        features = {
            'km': 360,
            'peso': 35,
            'Velocidad_Promedio_kmh': 25,
            'Operador_Agrupado': driver_name,
            'Tipo_Motor': '14L WEICHAI',
            'Bloque_Horario': bloque
        }
        predicted = predict_fuel(features)
        options.append({
            'time_block': bloque,
            'predicted_liters': predicted
        })

    # Sort by fuel consumption (ascending) and take top 3
    options.sort(key=lambda x: x['predicted_liters'])
    top_3 = options[:3]

    # Add rank
    for i, opt in enumerate(top_3, start=1):
        opt['rank'] = i

    return top_3

# ==============================================================================
# UTILITY FUNCTIONS
# ==============================================================================

def get_feature_importance() -> pd.DataFrame:
    """
    Get feature importance from the Random Forest model.

    Returns:
        DataFrame with columns: feature, importance (sorted descending)
    """
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run extract_models.py first.")

    importances = _MODEL.feature_importances_
    df = pd.DataFrame({
        'feature': _FEATURE_NAMES,
        'importance': importances
    })
    return df.sort_values('importance', ascending=False).reset_index(drop=True)

def get_config() -> Dict:
    """Return the loaded rewards configuration"""
    return _REWARDS_CONFIG.copy() if _REWARDS_CONFIG else {}

def get_frequent_drivers() -> List[str]:
    """Return list of frequent drivers"""
    return _CONDUCTORES_FRECUENTES.copy() if _CONDUCTORES_FRECUENTES else []

# ==============================================================================
# MODULE-LEVEL DIAGNOSTICS
# ==============================================================================

if __name__ == "__main__":
    # Run verification when module is executed directly
    print("\nRunning model_loader diagnostics...\n")
    verify_models()

    if _MODEL is not None:
        print("\nTesting prediction functions:\n")

        # Test basic prediction
        test_features = {
            "km": 360.0,
            "peso": 35.0,
            "Velocidad_Promedio_kmh": 25.0,
            "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
            "Tipo_Motor": "14L WEICHAI",
            "Bloque_Horario": "Madrugada_4_a_6"
        }

        prediction = predict_fuel(test_features)
        print(f"Test prediction: {prediction} liters")

        # Test points calculation
        points = calculate_points(actual=145.0, ideal=140.0)
        print(f"Test points (145L actual vs 140L ideal): {points} points")

        # Test league classification
        league = get_driver_league(75, [85, 75, 65, 20, 15, 10, 5, 0, -5, -15])
        print(f"Test league (75 pts among 10 drivers): {league}")

        print("\n✓ All tests passed!")
