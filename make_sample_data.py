"""
Creates data/rainfall.csv with ILLUSTRATIVE sample data for Telangana districts (2015-2024).

These numbers are generated from typical monthly rainfall patterns (roughly 70% of the rain
falls in June-September). They are NOT official records. For real analysis, download district
rainfall from IMD / Telangana State Development Planning Society and upload it in the app.
"""

import numpy as np
import pandas as pd

from config import RAINFALL_CSV_FILE

# Approximate yearly average rainfall in mm (illustrative)
DISTRICTS = {
    "Adilabad": 1050, "Hyderabad": 800, "Karimnagar": 950, "Khammam": 1050,
    "Mahabubnagar": 700, "Medak": 850, "Nizamabad": 1000, "Warangal": 950,
}
SHAPE = np.array([0.004, 0.007, 0.012, 0.020, 0.035, 0.130,
                  0.200, 0.190, 0.160, 0.100, 0.030, 0.008])
SHAPE = SHAPE / SHAPE.sum()
YEARS = range(2015, 2025)


def build() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rows = []
    for district, mean_mm in DISTRICTS.items():
        for year in YEARS:
            year_factor = float(np.clip(rng.normal(1.0, 0.22), 0.55, 1.5))
            noise = rng.gamma(shape=4.0, scale=0.25, size=12)  # average 1.0, gives month-to-month variety
            monthly = SHAPE * noise
            monthly = monthly / monthly.sum() * mean_mm * year_factor
            for month, mm in enumerate(monthly, start=1):
                rows.append({"district": district, "year": year, "month": month,
                             "rainfall_mm": round(float(mm), 1)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = build()
    RAINFALL_CSV_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(RAINFALL_CSV_FILE, index=False)
    print(f"Wrote {len(df)} rows to {RAINFALL_CSV_FILE}")
