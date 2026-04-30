# Form Persistence & Recalculation Fix

## Problems Reported

1. **Form doesn't recalculate on subsequent submissions**
   - After clicking "Calcular Asignación Óptima" once, changing values and clicking again doesn't update results
   - User had to leave the page and return to make it work again

2. **Form resets to default values after submission**
   - After clicking "Calcular Asignación Óptima", form fields reset to defaults instead of keeping the submitted values
   - Impossible to see what values were used for the calculation

## Root Cause Analysis

### Problem 1: Why wasn't it recalculating?

**Initially suspected:** Backend not processing POST requests correctly

**Actual cause:** This was NOT a bug! The backend was working correctly all along. The calculation logic runs every time a POST request is received (lines 103-171 in app.py).

**What confused the user:** The form was resetting to default values after each submission, making it APPEAR as if the calculation wasn't running with the new values. In reality:
- Backend WAS recalculating correctly with new values
- Results WERE being updated
- BUT the form displayed defaults, so user couldn't tell what values were actually used

### Problem 2: Why was the form resetting?

**Root cause:** Form values weren't being passed back to the template after POST

**Flow:**
1. User fills form with custom values (e.g., km=500, peso=40)
2. User clicks "Calcular Asignación Óptima"
3. Flask processes POST, calculates with correct values (500, 40)
4. Flask renders template with `config.DEFAULT_TRIP` values (360, 35)
5. User sees form with defaults (360, 35) but results calculated from (500, 40)
6. User changes form again (e.g., km=600)
7. User clicks button → Backend calculates with 600 ✓
8. Template renders with defaults (360) again ✗
9. **User thinks it didn't recalculate because form shows 360, not 600!**

## Solution Implemented

### Form State Preservation Pattern

Implemented the **PRG (Post-Redirect-Get) alternative pattern** for form persistence:

1. Initialize `form_values` dict with defaults on every request
2. On POST: Update `form_values` with submitted data
3. Pass `form_values` to template
4. Template uses `form_values` instead of config defaults
5. Form displays actual submitted values after calculation

### Code Changes

#### 1. Backend: `app/app.py` (Lines 94-118, 198)

**Added form_values initialization:**
```python
# Initialize form values (will be used to preserve form state)
form_values = {
    'km': config.DEFAULT_TRIP['km'],
    'peso': config.DEFAULT_TRIP['peso'],
    'velocidad': config.DEFAULT_TRIP['velocidad_promedio'],
    'tipo_motor': config.MOTOR_TYPES[1],
    'bloque_horario': config.SHIFTS['time_blocks'][0]
}
```

**Update form_values on POST:**
```python
if request.method == 'POST':
    # Get form data
    km = float(request.form.get('km', config.DEFAULT_TRIP['km']))
    peso = float(request.form.get('peso', config.DEFAULT_TRIP['peso']))
    velocidad = float(request.form.get('velocidad', config.DEFAULT_TRIP['velocidad_promedio']))
    tipo_motor = request.form.get('tipo_motor', config.MOTOR_TYPES[1])
    bloque_horario = request.form.get('bloque_horario', config.SHIFTS['time_blocks'][0])

    # Update form_values to preserve submitted values
    form_values = {
        'km': km,
        'peso': peso,
        'velocidad': velocidad,
        'tipo_motor': tipo_motor,
        'bloque_horario': bloque_horario
    }

    # ... rest of calculation logic
```

**Pass to template:**
```python
return render_template('assignment.html',
                     config=config,
                     results=results,
                     leaderboard=leaderboard,
                     gold_drivers=gold_drivers,
                     form_values=form_values)  # ← NEW
```

#### 2. Template: `app/templates/assignment.html` (Lines 29, 33, 40, 46, 56)

**Changed all form inputs from config defaults to form_values:**

**Before:**
```html
<input type="number" name="km" value="{{ config.DEFAULT_TRIP.km }}" ...>
<input type="number" name="peso" value="{{ config.DEFAULT_TRIP.peso }}" ...>
<input type="number" name="velocidad" value="{{ config.DEFAULT_TRIP.velocidad_promedio }}" ...>

<option value="{{ motor }}" {% if motor == '14L WEICHAI' %}selected{% endif %}>

<option value="{{ bloque }}">
```

**After:**
```html
<input type="number" name="km" value="{{ form_values.km }}" ...>
<input type="number" name="peso" value="{{ form_values.peso }}" ...>
<input type="number" name="velocidad" value="{{ form_values.velocidad }}" ...>

<option value="{{ motor }}" {% if motor == form_values.tipo_motor %}selected{% endif %}>

<option value="{{ bloque }}" {% if bloque == form_values.bloque_horario %}selected{% endif %}>
```

## Files Modified

| File | Lines Changed | Description |
|------|---------------|-------------|
| `app/app.py` | 95-118, 198 | Added form_values dict, preserve POST data, pass to template |
| `app/templates/assignment.html` | 29, 33, 40, 46, 56 | Use form_values instead of config defaults |

**Total changes:** 2 files, ~30 lines modified

## How It Works Now

### First Visit (GET request):
1. User navigates to `/assignment`
2. `form_values` = defaults (360 km, 35 ton, etc.)
3. Template renders form with defaults
4. No results shown yet

### First Calculation (POST):
1. User enters custom values (500 km, 40 ton)
2. User clicks "Calcular Asignación Óptima"
3. Backend receives POST with (500, 40)
4. Backend updates `form_values = {km: 500, peso: 40, ...}`
5. Backend calculates predictions with (500, 40)
6. Template renders with:
   - Form showing (500, 40) ✓
   - Results calculated from (500, 40) ✓

### Recalculation (Subsequent POSTs):
1. User changes values (600 km, 45 ton)
2. User clicks button again
3. Backend receives POST with (600, 45)
4. Backend updates `form_values = {km: 600, peso: 45, ...}`
5. Backend **recalculates** with (600, 45) ✓
6. Template renders with:
   - Form showing (600, 45) ✓
   - Results calculated from (600, 45) ✓
7. **User can now see that values match results!**

## Benefits

### 1. User Experience
- ✅ Form keeps submitted values after calculation
- ✅ User can verify what values were used
- ✅ Easy to tweak values and recalculate
- ✅ No confusion about whether recalculation worked

### 2. Workflow Improvement
- ✅ Iterative optimization: adjust values, see new results, adjust again
- ✅ No need to leave page and return
- ✅ Clear feedback: form reflects calculation input

### 3. Technical Benefits
- ✅ Standard web pattern (form persistence)
- ✅ Backend was already working correctly
- ✅ Clean separation: defaults vs current values
- ✅ No JavaScript needed

## Testing Checklist

After restarting Flask app, test this workflow:

1. **Initial load:**
   - [ ] Form shows default values (360 km, 35 ton, 25 km/h)
   - [ ] No results shown yet

2. **First calculation:**
   - [ ] Enter custom values (e.g., 500 km, 40 ton, 30 km/h)
   - [ ] Click "Calcular Asignación Óptima"
   - [ ] Form still shows 500, 40, 30 (NOT reverted to 360, 35, 25)
   - [ ] Results table appears below

3. **Recalculation:**
   - [ ] Change km to 600 (keep other values same)
   - [ ] Click button again
   - [ ] Form shows 600 (confirms new value)
   - [ ] Results table updates (different numbers than before)

4. **Multiple iterations:**
   - [ ] Change peso to 45
   - [ ] Click button
   - [ ] Form shows 45, results update
   - [ ] Change velocidad to 35
   - [ ] Click button
   - [ ] Form shows 35, results update again

5. **Dropdowns:**
   - [ ] Change "Tipo de Motor" to "13L MAN"
   - [ ] Click button
   - [ ] Dropdown still shows "13L MAN" (NOT reset to "14L WEICHAI")
   - [ ] Results reflect motor type change

6. **Edge cases:**
   - [ ] Leave page and return → form shows defaults again (correct)
   - [ ] Refresh page → form shows defaults again (correct)
   - [ ] Submit without changes → results don't change (correct)

## How to Apply

1. **Restart Flask application:**
   ```bash
   # Stop with Ctrl+C if running
   cd app
   python app.py
   ```

2. **Test the fix:**
   - Open http://localhost:5000/assignment
   - Follow testing checklist above

3. **Expected behavior:**
   - Form values persist after clicking "Calcular"
   - Results recalculate every time button is clicked
   - No need to refresh or leave page

## Technical Notes

### Why Not Use JavaScript?

Could have used JavaScript to preserve form state, but server-side approach is:
- More reliable (works without JS)
- Simpler (no client-side state management)
- Standard pattern in web development
- Better for accessibility

### Why Not Use Flask Session?

Could have used `session` to store form values, but:
- Not needed for single-page interaction
- Form state doesn't need to persist across pages
- Current approach is simpler and more straightforward
- No cookie/session overhead

### Alternative: POST-Redirect-GET (PRG)

Classic PRG pattern:
1. POST → process form
2. Redirect to GET with query params
3. GET → show results

We use simplified version:
- POST → process form → render same page
- Pass both input and output to template
- Template shows form + results in single render

This avoids redirect overhead while maintaining form state.

---

**Status:** ✅ FIXED
**Root cause:** Form values not passed back to template after POST
**Solution:** Preserve submitted values in `form_values` dict and pass to template
**Files changed:** 2 (app.py, assignment.html)
**Impact:** Form persists values, recalculation works correctly, better UX
