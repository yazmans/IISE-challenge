"""
Extract and serialize all model artifacts from Modelov2.ipynb

This script trains the Random Forest model and saves all artifacts needed
for the Flask web application to make predictions without re-running the notebook.

Run with: python extract_models.py

IMPORTANT: Requires BaseDatos_IISE_TO.xlsx - Sheet1.csv in the project root.
"""

import pandas as pd
import numpy as np
import os
import sys
import json
import joblib
from sklearn.model_selection import cross_val_score
from sklearn.ensemble import RandomForestRegressor

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)

print("=" * 70)
print("EXTRACTING MODEL ARTIFACTS FROM MODELOV2.ipynb")
print("=" * 70)

# ==============================================================================
# 1. LOAD AND PREPROCESS DATA (Faithful reproduction from notebook)
# ==============================================================================
print("\n[1/8] Loading and preprocessing data...")

# IMPORTANT: This CSV file must be present at runtime
csv_path = 'BaseDatos_IISE_TO.xlsx - Sheet1.csv'
if not os.path.exists(csv_path):
    raise FileNotFoundError(f"Required data file not found: {csv_path}")

df = pd.read_csv(csv_path)

# Clean numeric columns
columnas_numericas = ['km', 'Litros', 'Rend', 'peso']
for col in columnas_numericas:
    df[col] = df[col].astype(str).str.replace('"', '').str.replace(',', '.').astype(float)

# Create Tipo_Motor variable
df['Tipo_Motor'] = np.where(df['Unidad'] == 2934, '13L MAN', '14L WEICHAI')

# Process dates and times
df['Inicio (Hora)'] = df['Inicio (Hora)'].str.replace('a. m.', 'AM', regex=False).str.replace('p. m.', 'PM', regex=False)
df['Fin (Hora)'] = df['Fin (Hora)'].str.replace('a. m.', 'AM', regex=False).str.replace('p. m.', 'PM', regex=False)

df['Fecha_Hora_Inicio'] = pd.to_datetime(df['Fecha Inicio (Día)'] + ' ' + df['Inicio (Hora)'],
                                         format='%d/%m/%Y %I:%M:%S %p', errors='coerce')
df['Fecha_Hora_Fin'] = pd.to_datetime(df['Fecha Fin (Día)'] + ' ' + df['Fin (Hora)'],
                                      format='%d/%m/%Y %I:%M:%S %p', errors='coerce')

df['Duracion_Viaje_Horas'] = (df['Fecha_Hora_Fin'] - df['Fecha_Hora_Inicio']).dt.total_seconds() / 3600
df['Hora_Salida_Int'] = df['Fecha_Hora_Inicio'].dt.hour

# Assign time blocks (Bloque_Horario)
def asignar_bloque(hora):
    if pd.isna(hora):
        return 'Desconocido'
    if 4 <= hora <= 6:
        return 'Madrugada_4_a_6'
    elif hora >= 18 or hora <= 3:
        return 'Noche'
    else:
        return 'Día_Normal'

df['Bloque_Horario'] = df['Hora_Salida_Int'].apply(asignar_bloque)

# Assign exact shifts (Turno_Exacto)
def asignar_turno_exacto(hora):
    if pd.isna(hora):
        return 'Turno_Desconocido'
    elif 3 <= hora <= 4:
        return 'Turno_4AM'
    elif hora == 5:
        return 'Turno_5AM'
    elif 6 <= hora <= 8:
        return 'Turno_6AM'
    else:
        return 'Turno_9PM'

df['Turno_Exacto'] = df['Hora_Salida_Int'].apply(asignar_turno_exacto)

print("✓ Data loaded and preprocessed")

# ==============================================================================
# 2. FEATURE ENGINEERING
# ==============================================================================
print("\n[2/8] Engineering features...")

# Calculate average speed
df['Velocidad_Promedio_kmh'] = df['km'] / df['Duracion_Viaje_Horas']

# Group infrequent drivers
conteo_viajes = df['Operador'].value_counts()
conductores_frecuentes = conteo_viajes[conteo_viajes >= 3].index.tolist()
df['Operador_Agrupado'] = df['Operador'].apply(
    lambda x: x if x in conductores_frecuentes else 'NUEVO_O_INFRECUENTE'
)

# Save conductores_frecuentes list
with open('models/conductores_frecuentes.json', 'w', encoding='utf-8') as f:
    json.dump(conductores_frecuentes, f, ensure_ascii=False, indent=2)
print("✓ Saved: models/conductores_frecuentes.json")

# Select predictor variables
variables_predictoras = ['Operador_Agrupado', 'Tipo_Motor', 'Bloque_Horario', 'km', 'peso', 'Velocidad_Promedio_kmh']
X_bruto = df[variables_predictoras]
y = df['Litros']

# One-hot encoding
X_modelo = pd.get_dummies(X_bruto, columns=['Operador_Agrupado', 'Tipo_Motor', 'Bloque_Horario'])

print("✓ Feature engineering complete")

# ==============================================================================
# 3. OUTLIER REMOVAL
# ==============================================================================
print("\n[3/8] Removing outliers...")

df_limpio = df.copy()

def quitar_outliers(df_in, col_name):
    q1 = df_in[col_name].quantile(0.25)
    q3 = df_in[col_name].quantile(0.75)
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    return df_in[(df_in[col_name] >= limite_inferior) & (df_in[col_name] <= limite_superior)]

df_limpio = quitar_outliers(df_limpio, 'Velocidad_Promedio_kmh')
df_limpio = quitar_outliers(df_limpio, 'Litros')
df_limpio = quitar_outliers(df_limpio, 'Duracion_Viaje_Horas')

print(f"✓ Removed outliers: {len(df)} -> {len(df_limpio)} records")

# Rebuild features with clean data
df_limpio['Operador_Agrupado'] = df_limpio['Operador'].apply(
    lambda x: x if x in conductores_frecuentes else 'NUEVO_O_INFRECUENTE'
)
X_bruto_limpio = df_limpio[variables_predictoras]
y_limpia = df_limpio['Litros']
X_modelo_limpio = pd.get_dummies(X_bruto_limpio, columns=['Operador_Agrupado', 'Tipo_Motor', 'Bloque_Horario'])
X_modelo_limpio = X_modelo_limpio.reindex(columns=X_modelo.columns, fill_value=0)

# ==============================================================================
# 4. TRAIN RANDOM FOREST MODEL
# ==============================================================================
print("\n[4/8] Training Random Forest model...")

# IMPORTANT: Preserve random_state=42 from notebook
modelo_rf_mejorado = RandomForestRegressor(n_estimators=150, max_depth=10, random_state=42)

# Cross-validation scores (for information)
scores_mae = cross_val_score(modelo_rf_mejorado, X_modelo_limpio, y_limpia,
                             cv=5, scoring='neg_mean_absolute_error')
mae_promedio = np.abs(scores_mae.mean())
scores_r2 = cross_val_score(modelo_rf_mejorado, X_modelo_limpio, y_limpia,
                            cv=5, scoring='r2')
r2_promedio = scores_r2.mean()

print(f"  MAE (cross-validated): {mae_promedio:.2f} Litros")
print(f"  R2 (cross-validated): {r2_promedio:.2f}")

# Train on all clean data
modelo_rf_mejorado.fit(X_modelo_limpio, y_limpia)

# Save the trained model
joblib.dump(modelo_rf_mejorado, 'models/random_forest.pkl')
print("✓ Saved: models/random_forest.pkl")

# ==============================================================================
# 5. SAVE FEATURE NAMES
# ==============================================================================
print("\n[5/8] Saving feature names...")

feature_names = X_modelo_limpio.columns.tolist()
with open('models/feature_names.json', 'w', encoding='utf-8') as f:
    json.dump(feature_names, f, ensure_ascii=False, indent=2)
print(f"✓ Saved: models/feature_names.json ({len(feature_names)} features)")

# ==============================================================================
# 6. SAVE REWARDS CONFIGURATION
# ==============================================================================
print("\n[6/8] Saving rewards system configuration...")

rewards_config = {
    "points_rules": {
        "saved_more_than_2L": 10,
        "saved_0_to_2L": 5,
        "wasted_less_than_3L": 0,
        "wasted_3L_or_more": -5
    },
    "thresholds": {
        "save_threshold": -2,  # Negative = saved
        "neutral_upper": 3,     # Less than 3L wasted = neutral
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
        "min_rest_hours": 24,  # From notebook: 24 hours minimum rest
        "contingency_buffer_liters": 3.0
    }
}

with open('models/rewards_config.json', 'w', encoding='utf-8') as f:
    json.dump(rewards_config, f, indent=2)
print("✓ Saved: models/rewards_config.json")

# ==============================================================================
# 7. SAVE PREPROCESSING METADATA
# ==============================================================================
print("\n[7/8] Saving preprocessing metadata...")

preprocessing_meta = {
    "variables_predictoras": variables_predictoras,
    "categorical_columns": ["Operador_Agrupado", "Tipo_Motor", "Bloque_Horario"],
    "numeric_columns": ["km", "peso", "Velocidad_Promedio_kmh"],
    "one_hot_encoded": True,
    "outlier_method": "IQR (1.5 * IQR)",
    "outlier_columns": ["Velocidad_Promedio_kmh", "Litros", "Duracion_Viaje_Horas"],
    "reference_driver": "NUEVO_O_INFRECUENTE",  # Used for ideal baseline
    "driver_frequency_threshold": 3,  # Min trips to be considered "frecuente"
    "model_params": {
        "n_estimators": 150,
        "max_depth": 10,
        "random_state": 42
    }
}

with open('models/preprocessing_meta.json', 'w', encoding='utf-8') as f:
    json.dump(preprocessing_meta, f, indent=2)
print("✓ Saved: models/preprocessing_meta.json")

# ==============================================================================
# 8. CREATE EXAMPLE PREDICTION INPUT
# ==============================================================================
print("\n[8/8] Creating example prediction input...")

example_input = {
    "km": 360.0,
    "peso": 35.0,
    "Velocidad_Promedio_kmh": 25.0,
    "Operador_Agrupado": "SALAZAR ORTEGA EDGAR",
    "Tipo_Motor": "14L WEICHAI",
    "Bloque_Horario": "Madrugada_4_a_6"
}

with open('models/example_input.json', 'w', encoding='utf-8') as f:
    json.dump(example_input, f, indent=2)
print("✓ Saved: models/example_input.json")

# ==============================================================================
# SUMMARY
# ==============================================================================
print("\n" + "=" * 70)
print("✅ ALL MODEL ARTIFACTS EXTRACTED SUCCESSFULLY")
print("=" * 70)
print("\nFiles created in /models directory:")
print("  1. random_forest.pkl           - Trained RandomForest model")
print("  2. conductores_frecuentes.json - List of frequent drivers")
print("  3. feature_names.json          - Feature names in correct order")
print("  4. rewards_config.json         - Points, leagues, and shift config")
print("  5. preprocessing_meta.json     - Preprocessing pipeline metadata")
print("  6. example_input.json          - Example input format")
print("\nTo use in Flask app:")
print("  from model_loader import predict_fuel, assign_drivers, calculate_points")
print("=" * 70)
