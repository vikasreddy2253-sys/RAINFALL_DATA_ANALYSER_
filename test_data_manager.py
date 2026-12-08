"""Automated tests for the Rainfall Data Analyser. Run: python tests/test_data_manager.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from modules.data_manager import (
    analyse_year, annual_totals, classify_year, clean_rainfall, compare_districts,
    complete_years, farming_tip, long_term_average, monthly_series, season_totals,
    trend_per_year, trend_story, year_story,
)


def make_df():
    rows = []
    for year, scale in [(2021, 1.0), (2022, 2.0), (2023, 0.5)]:
        for m in range(1, 13):
            rows.append({"district": "Testpur", "year": year, "month": m, "rainfall_mm": 10 * scale})
    rows.append({"district": "Testpur", "year": 2024, "month": 6, "rainfall_mm": 50})  # incomplete year
    return pd.DataFrame(rows)


def test_clean_accepts_good_data():
    df, problems = clean_rainfall(make_df())
    assert problems == [] and len(df) == 37


def test_clean_reports_missing_columns():
    df, problems = clean_rainfall(pd.DataFrame({"district": ["A"], "year": [2020]}))
    assert df.empty and "Missing required column" in problems[0]


def test_clean_rejects_bad_rows():
    raw = pd.DataFrame({"district": ["A", "A", "A", "A"], "year": [2020, 2020, "abc", 2020],
                        "month": ["Jun", 13, 6, 7], "rainfall_mm": [10, 5, 5, -4]})
    df, problems = clean_rainfall(raw)
    assert len(df) == 1 and len(problems) == 3


def test_clean_flags_unrealistic_value_and_duplicates():
    raw = pd.DataFrame({"district": ["a", "a", "a"], "year": [2020] * 3,
                        "month": [1, 1, 2], "rainfall_mm": [5, 7, 9999]})
    df, problems = clean_rainfall(raw)
    assert len(df) == 1 and df.iloc[0]["rainfall_mm"] == 7 and len(problems) == 2


def test_month_names_are_understood():
    df, problems = clean_rainfall(pd.DataFrame({"district": ["A"], "year": [2020],
                                                "month": ["June"], "rainfall_mm": [100]}))
    assert problems == [] and int(df.iloc[0]["month"]) == 6


def test_monthly_series_fills_missing_months():
    df, _ = clean_rainfall(make_df())
    v = monthly_series(df, "Testpur", 2024)
    assert len(v) == 12 and v[5] == 50 and sum(v) == 50


def test_only_complete_years_count():
    df, _ = clean_rainfall(make_df())
    assert complete_years(df, "Testpur") == [2021, 2022, 2023]
    assert long_term_average(df, "Testpur") == round((120 + 240 + 60) / 3, 1)


def test_classification_bands():
    assert classify_year(130, 100)[0] == "Excess"
    assert classify_year(100, 100)[0] == "Normal"
    assert classify_year(70, 100)[0] == "Deficient"
    assert classify_year(30, 100)[0] == "Scanty"


def test_analyse_year_values():
    df, _ = clean_rainfall(make_df())
    s = analyse_year(df, "Testpur", 2022)
    assert s["total"] == 240 and s["category"] == "Excess" and s["monsoon_share"] == 33


def test_season_totals():
    t = season_totals([1] * 12)
    assert t["Monsoon (Jun-Sep)"] == 4 and t["Winter (Jan-Feb)"] == 2


def test_trend_and_text():
    df, _ = clean_rainfall(make_df())
    totals = annual_totals(df, "Testpur")
    assert trend_per_year(totals) is not None
    assert "Testpur" in trend_story("Testpur", totals)
    assert "2022" in year_story(analyse_year(df, "Testpur", 2022))
    assert "drain" in farming_tip("Excess")


def test_compare_districts_sorted():
    df, _ = clean_rainfall(make_df())
    other = df[df["district"] == "Testpur"].copy()
    other["district"] = "Otherpur"
    other["rainfall_mm"] = other["rainfall_mm"] * 3
    both = pd.concat([df, other])
    table = compare_districts(both, 2022)
    assert list(table["District"]) == ["Otherpur", "Testpur"]


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {name}: {exc!r}")
    print(f"\n{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
