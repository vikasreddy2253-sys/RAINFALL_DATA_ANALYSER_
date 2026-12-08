# 🌧️ Rainfall Data Analyser - Website

Python Hackathon A.Y. 2026-27 · PY-073 · Environment

A friendly website that explains Telangana rainfall in plain language.
**Python (Flask)** reads the CSV, analyses it and draws the charts; **HTML + CSS** templates show it.

> `data/rainfall.csv` is illustrative sample data (8 districts, 2015-2024), not official records.

## Run on your computer
```bash
pip install -r requirements.txt
python app.py            # open http://127.0.0.1:5000
python tests/test_website.py && python tests/test_data_manager.py
```

## Files
```text
app.py                   Flask routes (Python)
config.py                Constants
modules/data_manager.py  Loading, validation, analysis
modules/charts.py        Draws SVG charts in Python
templates/*.html         The pages (Jinja HTML)
static/style.css         Styling
data/rainfall.csv        Sample dataset
wsgi.py, Procfile        For hosting
```

## Get a live link (free)
### Option A: PythonAnywhere (simple, no card)
1. Create a free account at pythonanywhere.com.
2. Files tab: upload this folder (or upload the zip and run `unzip` in a Bash console).
3. Bash console: `pip install --user flask pandas numpy`
4. Web tab → Add a new web app → Manual configuration → pick your Python version.
5. Set "Source code" to the project folder. Open the WSGI file and replace its contents with:
   ```python
   import sys
   sys.path.insert(0, "/home/YOURUSERNAME/Rainfall_Data_Analyser_Website")
   from app import app as application
   ```
6. Click Reload. Your link is `https://YOURUSERNAME.pythonanywhere.com`.

### Option B: Render
Upload to GitHub, then create a new Web Service on render.com: build command `pip install -r requirements.txt`,
start command `gunicorn app:app`.
