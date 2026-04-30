"""
Configuration file for Fleet Fuel Optimization System

Brand colors, constants, and application settings
"""

# Company Information
COMPANY_NAME = "Transportes Orta"

# Brand Colors
PRIMARY_COLOR = "#14337d"  # Deep blue
ACCENT_COLOR = "#ef9131"   # Orange
SUCCESS_COLOR = "#28a745"
WARNING_COLOR = "#ffc107"
DANGER_COLOR = "#dc3545"

# Fuel Economics
FUEL_PRICE_MXN = 24.0  # Mexican Pesos per liter
FUEL_PRICE_USD = 1.33  # USD per liter (for reference)

# League Configuration (matches rewards_config.json)
LEAGUE_THRESHOLDS = {
    "gold_pct": 0.25,    # Top 25% → Gold
    "silver_pct": 0.50,  # Next 25% → Silver
    "bronze_pct": 1.0    # Rest → Bronze
}

# Points Rules (matches rewards_config.json)
POINTS_RULES = {
    "saved_more_than_2L": 10,
    "saved_0_to_2L": 5,
    "wasted_less_than_3L": 0,
    "wasted_3L_or_more": -5
}

# Shifts Configuration
SHIFTS = {
    "official": ["Turno_4AM", "Turno_5AM", "Turno_6AM", "Turno_9PM"],
    "time_blocks": ["Madrugada_4_a_6", "Noche", "Día_Normal"]
}

# Constraints
MIN_REST_HOURS = 24
CONTINGENCY_BUFFER_LITERS = 3.0

# Gold League Benefits
GOLD_SCHEDULE_OPTIONS_COUNT = 3  # Top 3 recommended slots

# Motor Types
MOTOR_TYPES = ["13L MAN", "14L WEICHAI"]

# Default Trip Parameters (for form defaults)
DEFAULT_TRIP = {
    "km": 360.0,
    "peso": 35.0,
    "velocidad_promedio": 25.0
}

# Logo path
COMPANY_LOGO_PATH = "/static/img/logo.jpg"

# Database
DATABASE_PATH = "fleet_optimizer.db"

# Inspection Categories
TIRE_CONDITIONS = ["Bueno", "Desgastado", "Requiere Reemplazo"]
BRAKE_CONDITIONS = ["Bueno", "Regular", "Requiere Atención"]
LIGHT_CONDITIONS = ["Todas Funcionando", "Problemas Detectados"]

SPARE_PARTS_CHECKLIST = [
    "Llanta de Refacción",
    "Triángulos Reflejantes",
    "Extintor",
    "Botiquín de Primeros Auxilios",
    "Gato Hidráulico",
    "Herramientas Básicas",
    "Cables Pasa Corriente"
]

# Dashboard Settings
DASHBOARD_RECENT_ACTIVITIES = 5
LEADERBOARD_TOP_N = 15
TOP_DRIVERS_COUNT = 10

# Pagination
INSPECTIONS_PER_PAGE = 20
TRIPS_PER_PAGE = 50
