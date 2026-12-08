"""
Configuration and constants for the Rainfall Data Analyser application.
"""

from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAINFALL_CSV_FILE = DATA_DIR / "rainfall.csv"

# Branding
APP_TITLE = "Rainfall Data Analyser"
APP_SUBTITLE = "Understanding rainfall trends in Telangana"
PROJECT_CODE = "PY-073"

# Data rules
REQUIRED_COLUMNS = ["district", "year", "month", "rainfall_mm"]
MIN_YEAR, MAX_YEAR = 1900, 2100
MAX_MONTHLY_MM = 1500  # anything above this in one month is treated as a typing mistake

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Indian seasons (month numbers)
SEASONS = {
    "Winter (Jan-Feb)": [1, 2],
    "Summer (Mar-May)": [3, 4, 5],
    "Monsoon (Jun-Sep)": [6, 7, 8, 9],
    "Post-monsoon (Oct-Dec)": [10, 11, 12],
}
MONSOON_MONTHS = SEASONS["Monsoon (Jun-Sep)"]

# IMD-style classification of a year, based on % difference from the district's long-term average
RAIN_CATEGORIES = ["Excess", "Normal", "Deficient", "Scanty"]
CATEGORY_ICONS = {"Excess": "🌊", "Normal": "🌦️", "Deficient": "🏜️", "Scanty": "🔥"}
CATEGORY_COLORS = {
    "Excess": "#0369A1",
    "Normal": "#15803D",
    "Deficient": "#C2410C",
    "Scanty": "#B91C1C",
}
