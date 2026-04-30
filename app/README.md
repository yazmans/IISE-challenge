# Fleet Fuel Optimization System

Professional web application for transport company fuel optimization with ML-powered driver assignment and rewards system.

## Features

### 📊 Dashboard
- Real-time KPIs: monthly fuel savings, fleet efficiency, Gold League drivers, inspections
- Interactive charts: top drivers, leaderboard, league distribution, inspection status
- Recent activity feeds

### 🎯 Assignment & Rewards
- ML-powered driver assignment recommendations
- Fuel consumption predictions per driver
- Points system with instant calculations
- League standings (Gold 🥇 / Silver 🥈 / Bronze 🥉)
- **Gold League Benefits**: Model-curated schedule recommendations

### 🔧 Vehicle Inspections
- Pre-trip and post-trip inspection logging
- Tire condition tracking (4 axles)
- Spare parts inventory checklist
- Maintenance status (brakes, lights, oil changes)
- Color-coded status indicators

## Tech Stack

**Backend**: Flask (Python 3.7+)
- Chosen for seamless integration with existing Python ML models
- Jinja2 templating for server-side rendering
- SQLite for data persistence

**Frontend**: HTML5 + CSS3 + Vanilla JS
- Chart.js for interactive visualizations
- Responsive design with CSS Grid/Flexbox
- Font Awesome icons

**ML Integration**:
- `model_loader.py`: Pre-trained Random Forest model
- Linear Programming optimization (PuLP)
- Pandas/NumPy for data processing

## Installation

### 1. Prerequisites
```bash
pip install -r requirements.txt
```

**Required packages**:
- Flask
- pandas
- numpy
- scikit-learn
- joblib
- pulp

### 2. Initialize Models
```bash
# Generate model artifacts (run once)
python extract_models.py
```

### 3. Run Application
```bash
# From project root
cd app
python app.py
```

Access at: **http://localhost:5000**

## Project Structure

```
app/
├── app.py                  # Main Flask application
├── config.py               # Configuration & constants
├── database.py             # SQLite schema & queries
├── templates/
│   ├── base.html          # Base layout with sidebar
│   ├── dashboard.html     # Executive dashboard
│   ├── assignment.html    # Driver assignment & rewards
│   └── inspections.html   # Vehicle inspection log
├── static/
│   ├── css/
│   │   └── style.css      # Brand styling (#14337d + #ef9131)
│   └── js/
│       └── dashboard.js   # Chart.js implementations
└── README.md

models/                     # ML model artifacts
├── random_forest.pkl
├── feature_names.json
├── conductores_frecuentes.json
├── rewards_config.json
└── ...

model_loader.py            # Clean API for Flask
extract_models.py          # Model training pipeline
```

## Database Schema

**drivers**: Driver profiles, points, league membership
**trips**: Trip history with fuel consumption & predictions
**inspections**: Pre/post-trip vehicle condition logs
**points_history**: Points accumulation over time

## Brand Guidelines

**Colors**:
- Primary: `#14337d` (Deep Blue)
- Accent: `#ef9131` (Orange)
- Success: `#28a745`
- Warning: `#ffc107`
- Danger: `#dc3545`

**Typography**:
- Headings: Poppins (Bold)
- Body: Inter (Regular)

## Configuration

Edit `app/config.py` to modify:
- Fuel prices (MXN/USD)
- League thresholds (25% Gold, 50% Silver)
- Points rules
- Rest hour requirements
- Shifts & time blocks

## API Endpoints

- `GET /` → Redirects to dashboard
- `GET /dashboard` → Executive dashboard
- `GET|POST /assignment` → Driver assignment form
- `GET|POST /inspections` → Vehicle inspection log
- `GET /api/data` → JSON metrics for AJAX refresh

## Demo Data

On first run, the system automatically seeds:
- **20 drivers** with synthetic performance history
- **60 trips** over last 30 days
- **40 vehicle inspections** with varied statuses

## Model Integration

The app uses `model_loader.py` which provides:
- `predict_fuel()`: Fuel consumption predictions
- `assign_drivers()`: Linear programming optimization
- `calculate_points()`: Rewards system logic
- `get_driver_league()`: League classification
- `get_gold_schedule_options()`: Premium schedule suggestions

All functions are extracted faithfully from `Modelov2.ipynb` without logic rewrites.

## Deployment Notes

**For hackathon demo**:
1. Ensure `BaseDatos_IISE_TO.xlsx - Sheet1.csv` is present
2. Run `python extract_models.py` once
3. Run `python app/app.py`
4. Access at http://localhost:5000

**For production**:
- Use PostgreSQL instead of SQLite
- Add authentication & user roles
- Implement file upload for inspection photos
- Add data export features (CSV/PDF reports)
- Deploy with Gunicorn + Nginx

## Troubleshooting

**"Model not loaded"**: Run `python extract_models.py`
**Unicode errors on Windows**: Fixed with UTF-8 encoding
**Database locked**: Restart Flask (SQLite limitation)

## Credits

Built for IISE Hackathon 2026
ML Models: Random Forest + PuLP Linear Programming
Framework: Flask + Chart.js
