# 🚀 Fleet Fuel Optimization System - Quick Start

## What Is This?

A professional web application for transport companies featuring:
- **ML-powered driver assignment** (Random Forest + Linear Programming)
- **Rewards & Leagues system** (Gold/Silver/Bronze)
- **Vehicle inspection logging**
- **Real-time dashboard** with interactive charts

Built for IISE Hackathon 2026.

---

## 📋 Prerequisites

- Python 3.7+ installed
- Command line access

---

## ⚡ Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Generate ML Models (Run Once)
```bash
python extract_models.py
```
*This trains the Random Forest model and saves artifacts (~30 seconds)*

### Step 3: Initialize Database (Run Once)
```bash
python init_db.py
```
*Creates SQLite database and seeds with 20 drivers, 60 trips, 40 inspections*

### Step 4: Start the Application

**Option A - Using startup script (easiest):**
```bash
# Windows
run_app.bat

# Linux/Mac
chmod +x run_app.sh
./run_app.sh
```

**Option B - Manual:**
```bash
cd app
python app.py
```

**Access at:** http://localhost:5000

---

## 🎯 What You'll See

### 1. Dashboard (`/dashboard`)
- 4 KPI cards: Monthly savings, fleet efficiency, Gold drivers, inspections
- Top 10 drivers chart (horizontal bar)
- League distribution (donut chart)
- Leaderboard with color-coded leagues
- Inspection status breakdown
- Recent activity feeds

### 2. Assignment & Rewards (`/assignment`)
- **Form**: Input trip parameters (distance, load, speed, motor type, time block)
- **ML Results**: Top 10 driver recommendations ranked by predicted fuel efficiency
- **Savings Calculator**: Shows fuel savings vs ideal baseline
- **Points System**: Instant points calculation per driver
- **Leaderboard**: Live rankings with Gold/Silver/Bronze badges
- **Gold Benefits**: Top 3 schedule recommendations for Gold League drivers

### 3. Vehicle Inspections (`/inspections`)
- **Inspection Form**:
  - Driver & truck selection
  - Pre-trip / Post-trip toggle
  - Tire condition (4 axles)
  - Spare parts checklist (7 items)
  - Maintenance status (brakes, lights, oil)
  - Observations fields
- **Recent Inspections Table**: Color-coded status (Bueno/Requiere Atención/Crítico)

---

## 🎨 Brand Colors

- **Primary**: `#14337d` (Deep Blue)
- **Accent**: `#ef9131` (Orange)
- Professional logistics/fleet SaaS aesthetic

---

## 📊 Key Features

### ML Integration
- **Random Forest**: Fuel consumption predictions
- **PuLP Linear Programming**: Optimal driver-to-shift assignment
- **Baseline Calculation**: Uses reference driver profile
- Models loaded from `model_loader.py` (extracted from `Modelov2.ipynb`)

### Rewards System
- **Points Rules**:
  - +10 points: Saved >2L
  - +5 points: Saved 0-2L
  - 0 points: Wasted <3L
  - -5 points: Wasted ≥3L
- **Leagues**:
  - Gold: Top 25%
  - Silver: Next 25%
  - Bronze: Rest
- **Gold Perks**: Model-curated schedule recommendations

### Database
- SQLite (fleet_optimizer.db)
- Tables: drivers, trips, inspections, points_history
- 20 seeded drivers with performance history
- 60 historical trips
- 40 inspection records

---

## 🛠️ Tech Stack

**Backend**:
- Flask 3.0 (Python)
- Pandas/NumPy for data
- Scikit-learn for ML
- PuLP for optimization

**Frontend**:
- Jinja2 templates
- Chart.js for visualizations
- Vanilla JavaScript
- CSS Grid/Flexbox (responsive)

**Why Flask?**
Perfect for integrating existing Python ML models with minimal boilerplate. Excellent Jinja2 templating and seamless pandas/sklearn integration.

---

## 📁 Project Structure

```
IISE-challenge/
├── app/
│   ├── app.py                 # Main Flask application
│   ├── config.py              # Configuration & constants
│   ├── database.py            # SQLite schema & queries
│   ├── templates/
│   │   ├── base.html          # Layout with sidebar
│   │   ├── dashboard.html     # Executive dashboard
│   │   ├── assignment.html    # Driver assignment
│   │   └── inspections.html   # Inspection log
│   └── static/
│       ├── css/style.css      # Brand styling
│       └── js/dashboard.js    # Chart.js charts
│
├── models/                    # ML artifacts (auto-generated)
│   ├── random_forest.pkl
│   ├── feature_names.json
│   └── ...
│
├── model_loader.py            # Clean API for Flask
├── extract_models.py          # Model training pipeline
├── init_db.py                 # Database initialization
├── requirements.txt           # Python dependencies
└── START_HERE.md             # This file!
```

---

## 🔧 Configuration

Edit `app/config.py` to customize:
- Fuel prices (MXN/USD)
- League thresholds
- Points rules
- Rest hour requirements (24h default)
- Shifts & time blocks

---

## 📈 Demo Data

Pre-seeded with realistic data:
- **20 drivers** (names from actual driver list)
- **60 trips** over last 30 days
- **40 inspections** with varied conditions
- Leagues automatically calculated

---

## 🚨 Troubleshooting

### "Model not loaded"
```bash
python extract_models.py
```

### "Database locked"
- Restart Flask
- SQLite single-write limitation

### Unicode errors (Windows)
- Fixed automatically with UTF-8 encoding

### Import errors
- Run from project root directory
- Ensure `__init__.py` exists in app/

---

## 🎓 For Judges

**Highlights**:
1. ✅ Fully functional 3-page web app
2. ✅ Real ML integration (not mocked)
3. ✅ Professional enterprise design
4. ✅ Interactive charts (Chart.js)
5. ✅ Complete CRUD for inspections
6. ✅ No placeholder content - all realistic
7. ✅ Responsive design
8. ✅ Clean, documented code

**Model Fidelity**:
- All logic extracted from `Modelov2.ipynb` without rewrites
- Random seed preserved (42)
- Feature engineering faithful to notebook
- Same preprocessing pipeline

**Deployment Ready**:
- Requirements.txt provided
- One-command database initialization
- Configuration externalized
- Error handling implemented

---

## 📞 Support

For hackathon questions, check:
- `app/README.md` - Detailed technical docs
- `MODEL_EXTRACTION_SUMMARY.md` - ML pipeline info
- `models/README.md` - Model artifacts docs

---

## 🏆 Next Steps

After demo:
1. Add authentication & user roles
2. Implement photo upload for inspections
3. Export reports (PDF/CSV)
4. Deploy with Gunicorn + Nginx
5. Migrate to PostgreSQL

---

**Ready to impress judges? Start the app and navigate to http://localhost:5000!** 🚛💨
