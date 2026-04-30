# 🔧 Troubleshooting Guide

## Common Issues & Solutions

---

### ❌ "Model artifacts missing" error

**Symptom:**
```
⚠ Warning: Could not load model artifacts: [Errno 2] No such file or directory: 'models\\random_forest.pkl'
```

**Solutions:**

1. **Run model extraction first:**
   ```bash
   python extract_models.py
   ```

2. **Verify models directory exists:**
   ```bash
   ls models/
   # Should show: random_forest.pkl, feature_names.json, etc.
   ```

3. **Check you're in the correct directory:**
   ```bash
   # You should be in: IISE-challenge/
   pwd  # or cd on Windows
   ```

4. **If models exist but still not loading, try:**
   ```bash
   # From project root
   python -c "import model_loader; model_loader.verify_models()"
   ```

**Root cause:** The app was looking for models in the wrong relative path. This has been fixed in `model_loader.py` to automatically search multiple locations.

---

### ❌ "No module named 'app'"

**Symptom:**
```
ModuleNotFoundError: No module named 'app'
```

**Solution:**
```bash
# Make sure __init__.py exists
ls app/__init__.py

# If missing, create it:
echo "" > app/__init__.py
```

---

### ❌ Unicode/Encoding errors on Windows

**Symptom:**
```
UnicodeEncodeError: 'charmap' codec can't encode character '\u2713'
```

**Solution:**
Already fixed in code with UTF-8 encoding. If you still see this:

```bash
# Set environment variable before running
set PYTHONIOENCODING=utf-8
python app/app.py
```

---

### ❌ "Database locked" error

**Symptom:**
```
sqlite3.OperationalError: database is locked
```

**Solutions:**

1. **Close any other processes using the database:**
   ```bash
   # Windows
   taskkill /F /IM python.exe

   # Linux/Mac
   killall python
   ```

2. **Delete and recreate database:**
   ```bash
   rm fleet_optimizer.db
   python init_db.py
   ```

3. **SQLite limitation:** Only one write at a time. For production, use PostgreSQL.

---

### ❌ "Address already in use" (Port 5000 busy)

**Symptom:**
```
OSError: [Errno 48] Address already in use
```

**Solutions:**

1. **Kill existing Flask process:**
   ```bash
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <PID> /F

   # Linux/Mac
   lsof -ti:5000 | xargs kill -9
   ```

2. **Use a different port:**
   Edit `app/app.py`, change last line:
   ```python
   app.run(debug=True, host='0.0.0.0', port=8080)  # Changed from 5000
   ```

---

### ❌ Charts not rendering

**Symptom:**
Dashboard shows blank spaces where charts should be.

**Root cause (FIXED):**
The `dashboardData` JavaScript variable was being defined AFTER the `dashboard.js` file loaded, causing the charts to fail silently. This has been fixed by reordering the script tags in `dashboard.html`.

**If you still see blank charts:**

1. **Hard refresh browser cache:**
   - Ctrl+Shift+R (Windows/Linux)
   - Cmd+Shift+R (Mac)
   - This ensures you get the updated template

2. **Check browser console for errors:**
   - Press F12
   - Look for JavaScript errors like "dashboardData is not defined"

3. **Verify script order in page source:**
   - Right-click → View Page Source
   - Confirm `dashboardData` variable is defined BEFORE `dashboard.js` loads:
   ```html
   <script>
   const dashboardData = { ... };
   </script>
   <script src="/static/js/dashboard.js"></script>
   ```

4. **Verify Chart.js loaded:**
   - View page source
   - Confirm this line exists:
   ```html
   <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
   ```

5. **Check data is being passed:**
   - View page source in dashboard
   - Look for `dashboardData` JavaScript object with actual data (not empty arrays)

---

### ❌ "Template not found" error

**Symptom:**
```
jinja2.exceptions.TemplateNotFound: base.html
```

**Solution:**
```bash
# Verify templates directory structure
ls app/templates/
# Should show: base.html, dashboard.html, assignment.html, inspections.html

# Make sure you're running from correct directory
cd app
python app.py
```

---

### ❌ "'now' is undefined" in Jinja2 template

**Symptom:**
```
jinja2.exceptions.UndefinedError: 'now' is undefined
```

**Solution:**
This error has been fixed. The date/time fields now auto-populate using JavaScript instead of Jinja2's `now()` function. If you still see this error, make sure you have the latest version of `inspections.html`.

**To verify the fix:**
```bash
# Check that inspections.html has the extra_js block at the end
grep -A 5 "extra_js" app/templates/inspections.html
```

---

### ❌ CSS not loading / styling broken

**Symptom:**
Page loads but has no styling (plain HTML).

**Solutions:**

1. **Verify static directory:**
   ```bash
   ls app/static/css/style.css
   ls app/static/js/dashboard.js
   ```

2. **Check Flask static URL:**
   - Visit: http://localhost:5000/static/css/style.css
   - Should show CSS content

3. **Hard refresh browser:**
   - Ctrl+Shift+R

---

### ❌ Database not seeding

**Symptom:**
Dashboard shows all zeros, no drivers.

**Solution:**
```bash
# Manually run database initialization
python init_db.py

# Verify data was created
python -c "from app.database import Database; db = Database(); db.connect(); print(db.get_all_drivers())"
```

---

### ❌ Import errors with model_loader

**Symptom:**
```
ModuleNotFoundError: No module named 'model_loader'
```

**Solution:**
```bash
# Make sure model_loader.py is in project root
ls model_loader.py

# Verify Python path
python -c "import sys; print(sys.path)"

# Run from project root, not app/
cd ..  # if you're in app/
python app/app.py
```

---

### ❌ Dependencies missing

**Symptom:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```bash
# Install all requirements
pip install -r requirements.txt

# Verify installation
pip list | grep -i flask
pip list | grep -i pandas
```

---

### ❌ Assignment form not working

**Symptom:**
Click "Calcular Asignación Óptima" but nothing happens.

**Solutions:**

1. **Check form validation:**
   - All fields marked "required" must be filled
   - Numbers must be valid (no text)

2. **Check browser console:**
   - F12 → Console tab
   - Look for JavaScript errors

3. **Check Flask logs:**
   - Terminal where you ran `python app.py`
   - Look for error messages

---

### ❌ Inspections not saving

**Symptom:**
Submit inspection form but data doesn't appear in table.

**Solutions:**

1. **Check for flash message:**
   - Should see green success message at top
   - If red error, read the message

2. **Verify database write:**
   ```bash
   python -c "from app.database import Database; db = Database(); print(len(db.get_recent_inspections()))"
   ```

3. **Check form validation:**
   - Driver and Truck ID are required
   - Date and time are required

---

## 🆘 Still Having Issues?

### Check Logs
```bash
# Run Flask with verbose output
cd app
python app.py 2>&1 | tee flask.log
```

### Verify Complete Setup
```bash
# 1. Check models
python -c "import model_loader; model_loader.verify_models()"

# 2. Check database
python -c "from app.database import Database; db = Database(); db.connect(); print('DB OK')"

# 3. Check Flask imports
cd app
python -c "import app; print('Flask OK')"
```

### System Requirements
- Python 3.7+
- 500MB free disk space
- Modern browser (Chrome, Firefox, Edge)

### Quick Reset
```bash
# Nuclear option: start fresh
rm fleet_optimizer.db
rm -rf models/
python extract_models.py
python init_db.py
cd app && python app.py
```

---

## 📞 For Hackathon Support

If all else fails:
1. Take screenshot of error
2. Copy full error message
3. Note what step you're on
4. Check `START_HERE.md` for correct procedure

Most issues are solved by:
- Running `python extract_models.py` from project root
- Running from correct directory (`cd app`)
- Having all dependencies installed (`pip install -r requirements.txt`)
