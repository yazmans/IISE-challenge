# Model Artifacts Documentation

This directory contains all serialized model artifacts extracted from `Modelov2.ipynb` for use in the Flask web application.

## 📁 Files

### 1. `random_forest.pkl` (Binary)
**What it contains:**
- Trained `RandomForestRegressor` (scikit-learn)
- Parameters: `n_estimators=150`, `max_depth=10`, `random_state=42`
- Trained on 69 cleaned records (outliers removed via IQR method)
- Cross-validated MAE: ~5.55 liters, R²: ~-0.03

**Input:** 19 features (see feature_names.json)
**Output:** Predicted fuel consumption in liters (float)

---

### 2. `feature_names.json`
**What it contains:**
List of 19 feature names in the **exact order** the model expects:

```json
[
  "km",
  "peso",
  "Velocidad_Promedio_kmh",
  "Operador_Agrupado_APANECATL MORENO SAUL",
  "Operador_Agrupado_ARELLANO ALBERTO IGNACIO",
  ...
  "Tipo_Motor_13L MAN",
  "Tipo_Motor_14L WEICHAI",
  "Bloque_Horario_Madrugada_4_a_6",
  "Bloque_Horario_Noche"
]
```

**Feature types:**
- **Numeric (3):** `km`, `peso`, `Velocidad_Promedio_kmh`
- **One-hot encoded driver (12):** All driver names + `NUEVO_O_INFRECUENTE` for infrequent drivers
- **One-hot encoded motor (2):** `13L MAN`, `14L WEICHAI`
- **One-hot encoded time block (2):** `Madrugada_4_a_6`, `Noche` (Día_Normal is implicit when both are False)

---

### 3. `conductores_frecuentes.json`
**What it contains:**
List of driver names with ≥3 trips in the training dataset:

```json
[
  "APANECATL MORENO SAUL",
  "ARELLANO ALBERTO IGNACIO",
  "ARIAS MENDOZA LUIS ENRIQUE",
  ...
]
```

**Usage:** Drivers **not** in this list are labeled as `NUEVO_O_INFRECUENTE` during preprocessing.

---

### 4. `rewards_config.json`
**What it contains:**
Configuration for the rewards and leagues system:

```json
{
  "points_rules": {
    "saved_more_than_2L": 10,
    "saved_0_to_2L": 5,
    "wasted_less_than_3L": 0,
    "wasted_3L_or_more": -5
  },
  "thresholds": {
    "save_threshold": -2,
    "neutral_upper": 3
  },
  "leagues": {
    "gold_pct": 0.25,
    "silver_pct": 0.50
  },
  "shifts": {
    "official_shifts": ["Turno_4AM", "Turno_5AM", "Turno_6AM", "Turno_9PM"],
    "time_blocks": ["Madrugada_4_a_6", "Noche", "Día_Normal"]
  },
  "constraints": {
    "min_rest_hours": 24,
    "contingency_buffer_liters": 3.0
  }
}
```

---

### 5. `preprocessing_meta.json`
**What it contains:**
Metadata about the preprocessing pipeline:

```json
{
  "variables_predictoras": [
    "Operador_Agrupado",
    "Tipo_Motor",
    "Bloque_Horario",
    "km",
    "peso",
    "Velocidad_Promedio_kmh"
  ],
  "categorical_columns": ["Operador_Agrupado", "Tipo_Motor", "Bloque_Horario"],
  "numeric_columns": ["km", "peso", "Velocidad_Promedio_kmh"],
  "one_hot_encoded": true,
  "outlier_method": "IQR (1.5 * IQR)",
  "outlier_columns": ["Velocidad_Promedio_kmh", "Litros", "Duracion_Viaje_Horas"],
  "reference_driver": "NUEVO_O_INFRECUENTE",
  "driver_frequency_threshold": 3,
  "model_params": {
    "n_estimators": 150,
    "max_depth": 10,
    "random_state": 42
  }
}
```

**Key details:**
- **Reference driver:** `NUEVO_O_INFRECUENTE` is used for calculating ideal baseline (neutral driver profile)
- **Outlier removal:** Applied IQR method to `Velocidad_Promedio_kmh`, `Litros`, `Duracion_Viaje_Horas`
- **Frequency threshold:** Drivers with <3 trips → `NUEVO_O_INFRECUENTE`

---

### 6. `example_input.json`
**What it contains:**
Example input format for predictions:

```json
{
  "km": 360.0,
  "peso": 35.0,
  "Velocidad_Promedio_kmh": 25.0,
  "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
  "Tipo_Motor": "14L WEICHAI",
  "Bloque_Horario": "Madrugada_4_a_6"
}
```

---

## 🔄 Regenerating Artifacts

If the training data changes or you need to retrain the model:

```bash
python extract_models.py
```

**Requirements:**
- Python 3.7+
- pandas, numpy, scikit-learn, joblib
- `BaseDatos_IISE_TO.xlsx - Sheet1.csv` must be present in project root

**What it does:**
1. Loads and cleans the CSV data
2. Engineers features (velocity, driver grouping, time blocks)
3. Removes outliers via IQR method
4. Trains RandomForest with cross-validation
5. Saves all 6 artifact files to `/models`

**Expected output:**
```
[1/8] Loading and preprocessing data...
✓ Data loaded and preprocessed
[2/8] Engineering features...
✓ Saved: models/conductores_frecuentes.json
...
✅ ALL MODEL ARTIFACTS EXTRACTED SUCCESSFULLY
```

---

## 🚀 Using in Flask App

### Basic Usage

```python
from model_loader import (
    predict_fuel,
    assign_drivers,
    calculate_points,
    get_driver_league,
    get_gold_schedule_options,
    verify_models
)

# 1. Verify models loaded
verify_models()

# 2. Predict fuel for a trip
features = {
    "km": 360.0,
    "peso": 35.0,
    "Velocidad_Promedio_kmh": 25.0,
    "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}
predicted_liters = predict_fuel(features)  # Returns: 140.45

# 3. Calculate ideal baseline (no driver)
trip_features = {
    "km": 360.0,
    "peso": 35.0,
    "Velocidad_Promedio_kmh": 25.0,
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}
ideal = predict_ideal_baseline(trip_features)  # Returns: 142.10

# 4. Calculate points
points = calculate_points(actual=145.0, ideal=140.0)  # Returns: 0

# 5. Optimize driver assignments
drivers = ["SALAZAR ORTEGA EDGAR", "APANECATL MORENO SAUL"]
shift_loads = {
    "Turno_4AM": 35.5,
    "Turno_5AM": 34.2,
    "Turno_6AM": 33.8,
    "Turno_9PM": 35.0
}
assignments = assign_drivers(drivers, shift_loads)
# Returns DataFrame:
#   Shift       Driver                    Predicted_Liters  Load_Tons
#   Turno_4AM   SALAZAR ORTEGA EDGAR      135.26           35.5
#   ...

# 6. Get Gold League schedule recommendations
options = get_gold_schedule_options("SALAZAR ORTEGA EDGAR")
# Returns: [
#   {"rank": 1, "time_block": "Madrugada_4_a_6", "predicted_liters": 140.45},
#   ...
# ]

# 7. Determine league
league = get_driver_league(
    total_points=75,
    all_driver_points=[85, 75, 65, 20, 15, 10, 5, 0, -5, -15]
)  # Returns: "Oro"
```

---

## 📊 Model Performance

**Cross-validation metrics (5-fold):**
- MAE: 5.55 liters
- R²: -0.03

**Training data:**
- Total records: 75 (original)
- After outlier removal: 69
- Features: 19 (3 numeric + 16 one-hot encoded)

**Outliers removed by IQR method from:**
- `Velocidad_Promedio_kmh`
- `Litros`
- `Duracion_Viaje_Horas`

---

## 🔍 Feature Importance

To view which features matter most:

```python
from model_loader import get_feature_importance

importance_df = get_feature_importance()
print(importance_df.head(10))
```

---

## ⚙️ Configuration Access

```python
from model_loader import get_config, get_frequent_drivers

# Get rewards config
config = get_config()
print(config['points_rules'])

# Get list of frequent drivers
drivers = get_frequent_drivers()
```

---

## 🐛 Troubleshooting

### Error: "Model not loaded. Run extract_models.py first."
**Solution:** Models not found. Run:
```bash
python extract_models.py
```

### Error: "Required data file not found: BaseDatos_IISE_TO.xlsx - Sheet1.csv"
**Solution:** Ensure CSV file is in project root directory.

### Import error: "No module named 'model_loader'"
**Solution:** Ensure you're running from project root, or add to PYTHONPATH:
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/IISE-challenge"
```

---

## 📝 Notes

1. **Random seed preserved:** `random_state=42` ensures reproducibility
2. **Driver grouping:** Infrequent drivers (<3 trips) → `NUEVO_O_INFRECUENTE`
3. **Time blocks vs Shifts:**
   - **Blocks:** `Madrugada_4_a_6`, `Noche`, `Día_Normal` (for model input)
   - **Shifts:** `Turno_4AM`, `Turno_5AM`, `Turno_6AM`, `Turno_9PM` (for scheduling)
4. **Rest constraint:** 24 hours minimum rest between trips (enforced in `assign_drivers`)
5. **Baseline driver:** `NUEVO_O_INFRECUENTE` represents a "neutral" driver for fair comparison

---

## 📚 References

- Source notebook: `Modelov2.ipynb`
- Training script: `extract_models.py`
- Loader module: `model_loader.py`
- Data source: `BaseDatos_IISE_TO.xlsx - Sheet1.csv`
