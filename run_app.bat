@echo off
echo ============================================================
echo Fleet Fuel Optimization System - Startup
echo ============================================================
echo.

REM Change to app directory
cd app

echo Starting Flask application...
echo.
echo Access the application at: http://localhost:5000
echo.
echo Press CTRL+C to stop the server
echo ============================================================
echo.

python app.py

pause
