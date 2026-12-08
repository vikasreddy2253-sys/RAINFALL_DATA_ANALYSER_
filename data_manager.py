"""
Data loading, validation and analysis for the Rainfall Data Analyser.

Everything here is plain Python + pandas (no Streamlit), so it can be tested on its own.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from config import (
    MAX_MONTHLY_MM,
    MAX_YEAR,
    MIN_YEAR,
    MONSOON_MONTHS,
    MONTHS,
    REQUIRED_COLUMNS,
    SEASONS,
)


# ----------------------------------------------------------------------------
# Loading and validation
# ----------------------------------------------------------------------------
def clean_rainfall(raw: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Validate a rainfall table. Returns (clean_dataframe, list_of_problems)."""
    problems: List[str] = []
    df = raw.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            f"Missing required column(s): {', '.join(missing)}. "
            f"Your file needs: {', '.join(REQUIRED_COLUMNS)}."
        ]

    df = df[REQUIRED_COLUMNS].copy()
    df["district"] = df["district"].astype(str).str.strip().str.title()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["rainfall_mm"] = pd.to_numeric(df["rainfall_mm"], errors="coerce")
    df["month"] = df["month"].apply(_parse_month)

    keep = pd.Series(True, index=df.index)
    for idx, row in df.iterrows():
        line = idx + 2  # +1 for the header row, +1 because rows start at 1
        if not row["district"] or row["district"].lower() == "nan":
            problems.append(f"Row {line}: district is empty.")
        elif pd.isna(row["year"]) or not (MIN_YEAR <= row["year"] <= MAX_YEAR):
            problems.append(f"Row {line}: year is missing or not between {MIN_YEAR} and {MAX_YEAR}.")
        elif pd.isna(row["month"]):
            problems.append(f"Row {line}: month must be 1-12 or a name like 'Jun'.")
        elif pd.isna(row["rainfall_mm"]) or row["rainfall_mm"] < 0:
            problems.append(f"Row {line}: rainfall must be a number of 0 or more.")
        elif row["rainfall_mm"] > MAX_MONTHLY_MM:
            problems.append(f"Row {line}: {row['rainfall_mm']} mm in one month looks like a typing mistake.")
        else:
            continue
        keep[idx] = False

    df = df[keep].copy()
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)

    dupes = int(df.duplicated(subset=["district", "year", "month"], keep="last").sum())
    if dupes:
        problems.append(f"{dupes} duplicate district/year/month row(s) found; the last one was kept.")
        df = df.drop_duplicates(subset=["district", "year", "month"], keep="last")

    return df.sort_values(["district", "year", "month"]).reset_index(drop=True), problems


def _parse_month(value) -> float:
    """Accept 1-12, '6', 'Jun' or 'June'. Anything else becomes NaN."""
    try:
        m = int(float(value))
        return m if 1 <= m <= 12 else np.nan
    except (TypeError, ValueError):
        pass
    text = str(value).strip().title()[:3]
    return MONTHS.index(text) + 1 if text in MONTHS else np.nan


def load_rainfall(path) -> Tuple[pd.DataFrame, List[str]]:
    """Read a CSV file (path or file-like object) and validate it."""
    return clean_rainfall(pd.read_csv(path))


# ----------------------------------------------------------------------------
# Basic lookups
# ----------------------------------------------------------------------------
def list_districts(df: pd.DataFrame) -> List[str]:
    return sorted(df["district"].unique())


def list_years(df: pd.DataFrame, district: str) -> List[int]:
    return sorted(int(y) for y in df.loc[df["district"] == district, "year"].unique())


def monthly_series(df: pd.DataFrame, district: str, year: int) -> List[float]:
    """Return 12 values (Jan..Dec). Months with no record are 0.0."""
    part = df[(df["district"] == district) & (df["year"] == year)]
    by_month: Dict[int, float] = dict(zip(part["month"], part["rainfall_mm"]))
    return [float(by_month.get(m, 0.0)) for m in range(1, 13)]


def complete_years(df: pd.DataFrame, district: str) -> List[int]:
    """Years that have all 12 months recorded (only these are used for averages)."""
    part = df[df["district"] == district]
    counts = part.groupby("year")["month"].nunique()
    return sorted(int(y) for y in counts[counts == 12].index)


def annual_totals(df: pd.DataFrame, district: str) -> pd.Series:
    """Total rainfall per complete year for one district (index = year)."""
    years = complete_years(df, district)
    part = df[(df["district"] == district) & (df["year"].isin(years))]
    return part.groupby("year")["rainfall_mm"].sum().round(1)


def long_term_average(df: pd.DataFrame, district: str) -> Optional[float]:
    totals = annual_totals(df, district)
    return round(float(totals.mean()), 1) if len(totals) else None


# ----------------------------------------------------------------------------
# Analysis
# ----------------------------------------------------------------------------
def classify_year(total: float, average: float) -> Tuple[str, float]:
    """IMD-style category from % difference to the long-term average."""
    pct = (total - average) / average * 100 if average else 0.0
    if pct >= 20:
        label = "Excess"
    elif pct > -20:
        label = "Normal"
    elif pct > -60:
        label = "Deficient"
    else:
        label = "Scanty"
    return label, round(pct, 1)


def season_totals(values: List[float]) -> Dict[str, float]:
    return {name: round(sum(values[m - 1] for m in months), 1) for name, months in SEASONS.items()}


def analyse_year(df: pd.DataFrame, district: str, year: int) -> Dict:
    """Everything the interface needs for one district-year."""
    values = monthly_series(df, district, year)
    total = round(sum(values), 1)
    avg = long_term_average(df, district)
    peak = max(values)
    low = min(values)
    monsoon = sum(values[m - 1] for m in MONSOON_MONTHS)
    category, pct = classify_year(total, avg) if avg else ("Normal", 0.0)
    return {
        "district": district,
        "year": year,
        "values": values,
        "total": total,
        "average_per_month": round(total / 12, 1),
        "wettest_month": MONTHS[values.index(peak)],
        "wettest_mm": round(peak, 1),
        "driest_month": MONTHS[values.index(low)],
        "driest_mm": round(low, 1),
        "monsoon_share": round(monsoon / total * 100) if total else 0,
        "long_term_average": avg,
        "category": category,
        "pct_from_average": pct,
        "seasons": season_totals(values),
    }


def trend_per_year(totals: pd.Series) -> Optional[float]:
    """Straight-line slope in mm per year (needs at least 3 years)."""
    if len(totals) < 3:
        return None
    slope, _ = np.polyfit(totals.index.astype(float), totals.values.astype(float), 1)
    return round(float(slope), 1)


def compare_districts(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Annual total of every district that has all 12 months for the given year."""
    rows = []
    for d in list_districts(df):
        if year in complete_years(df, d):
            total = float(annual_totals(df, d).get(year, 0.0))
            avg = long_term_average(df, d)
            cat, pct = classify_year(total, avg)
            rows.append({"District": d, "Total (mm)": total, "Long-term avg (mm)": avg,
                         "Difference (%)": pct, "Category": cat})
    out = pd.DataFrame(rows)
    return out.sort_values("Total (mm)", ascending=False).reset_index(drop=True) if len(out) else out


# ----------------------------------------------------------------------------
# Plain-language text
# ----------------------------------------------------------------------------
def year_story(s: Dict) -> str:
    """A short, friendly summary written like a person would say it."""
    text = (
        f"In {s['year']}, {s['district']} received about {s['total']:.0f} mm of rain. "
        f"{s['wettest_month']} was the wettest month ({s['wettest_mm']:.0f} mm) and "
        f"{s['driest_month']} was the driest ({s['driest_mm']:.0f} mm). "
        f"About {s['monsoon_share']}% of the year's rain fell in the monsoon months (June to September)."
    )
    if s["long_term_average"]:
        diff = abs(s["pct_from_average"])
        direction = "more" if s["pct_from_average"] >= 0 else "less"
        text += (
            f" Compared with the usual {s['long_term_average']:.0f} mm for this district, "
            f"that is {diff:.0f}% {direction} than normal, so the year counts as {s['category'].lower()}."
        )
    return text


def farming_tip(category: str) -> str:
    tips = {
        "Excess": "Plenty of water this year. Make sure fields drain well, and watch for fungal disease in standing crops.",
        "Normal": "A balanced year. Normal sowing plans for paddy, cotton and pulses should work well.",
        "Deficient": "Rain was below normal. Consider drought-tolerant crops like millets or pulses, mulching, and drip irrigation.",
        "Scanty": "Very little rain. Plan for water storage, short-duration crops and check for drought support schemes.",
    }
    return tips.get(category, tips["Normal"])


def trend_story(district: str, totals: pd.Series) -> str:
    slope = trend_per_year(totals)
    if slope is None:
        return f"We need at least 3 complete years of data to describe a trend for {district}."
    if abs(slope) < 5:
        return f"Rainfall in {district} has stayed fairly steady over {len(totals)} years."
    word = "rising" if slope > 0 else "falling"
    return (f"Rainfall in {district} has been {word} by about {abs(slope):.0f} mm per year "
            f"over {len(totals)} years of data.")
