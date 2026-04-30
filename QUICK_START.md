# Quick Start Guide: Model Integration

## 🚀 Getting Started in 3 Steps

### Step 1: Generate Model Files (Run Once)
```bash
python extract_models.py
```
✓ Creates `/models` directory with 6 files
✓ Takes ~10 seconds

### Step 2: Import in Your Flask App
```python
from model_loader import (
    predict_fuel,
    assign_drivers,
    calculate_points,
    get_driver_league,
    get_gold_schedule_options
)
```

### Step 3: Use the Functions
```python
# Example: Predict fuel consumption
features = {
    "km": 360.0,
    "peso": 35.0,
    "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}
liters = predict_fuel(features)  # Returns: 134.85
```

---

## 📋 API Cheat Sheet

### Prediction
```python
predict_fuel(features: dict) -> float
```
**Input:** km, peso, Operador_Agrupado, Tipo_Motor, Bloque_Horario
**Output:** Predicted liters

### Optimization
```python
assign_drivers(drivers: list, shift_loads: dict) -> DataFrame
```
**Input:** Driver names + shift weights
**Output:** Optimized assignments (DataFrame)

### Rewards
```python
calculate_points(actual: float, ideal: float) -> int
```
**Returns:** -5, 0, 5, or 10 points

### Leagues
```python
get_driver_league(points: int, all_points: list) -> str
```
**Returns:** "Oro", "Plata", or "Bronce"

### Gold Benefits
```python
get_gold_schedule_options(driver: str) -> list
```
**Returns:** Top 3 best time slots

---

## 🛠️ Testing

```bash
# Quick test
python model_loader.py

# Full integration test
python test_model_integration.py
```

---

## 📊 Input Formats

### Driver Features (for prediction)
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

### Shift Loads (for optimization)
```json
{
  "Turno_4AM": 35.5,
  "Turno_5AM": 34.2,
  "Turno_6AM": 33.8,
  "Turno_9PM": 35.0
}
```

---

## 🔥 Common Flask Routes

```python
from flask import Flask, request, jsonify
from model_loader import predict_fuel, assign_drivers

app = Flask(__name__)

@app.route('/api/predict', methods=['POST'])
def predict():
    return jsonify({
        "predicted_liters": predict_fuel(request.json)
    })

@app.route('/api/optimize', methods=['POST'])
def optimize():
    data = request.json
    result = assign_drivers(data['drivers'], data['shift_loads'])
    return jsonify(result.to_dict('records'))
```

---

## ⚠️ Important Constants

- **Min rest hours:** 24
- **Gold threshold:** Top 25%
- **Silver threshold:** Top 50%
- **Points:** +10, +5, 0, -5
- **Shifts:** 4AM, 5AM, 6AM, 9PM

---

## 🐛 Troubleshooting

| Error | Solution |
|-------|----------|
| "Model not loaded" | Run `python extract_models.py` |
| "CSV file not found" | Ensure `BaseDatos_IISE_TO.xlsx - Sheet1.csv` exists |
| Import error | Check you're in project root directory |

---

## 📖 Full Documentation

- **Detailed API:** `models/README.md`
- **Complete summary:** `MODEL_EXTRACTION_SUMMARY.md`
- **Source notebook:** `Modelov2.ipynb`
