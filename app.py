"""
Rainfall Data Analyser - website (Flask + HTML templates)
Python Hackathon A.Y. 2026-27, project PY-073.

Python does the work (reading CSV, analysing, drawing charts); Jinja HTML templates show it.
Run locally:  python app.py   then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request

from config import APP_SUBTITLE, APP_TITLE, CATEGORY_COLORS, CATEGORY_ICONS, MONTHS, RAINFALL_CSV_FILE
from modules.charts import bar_chart, line_chart
from modules.data_manager import (
    analyse_year, annual_totals, classify_year, compare_districts, complete_years, farming_tip,
    list_districts, list_years, load_rainfall, long_term_average, trend_story, year_story,
)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # uploads up to 2 MB

DF, _ = load_rainfall(RAINFALL_CSV_FILE)


@app.context_processor
def inject_globals():
    return {"app_title": APP_TITLE, "app_subtitle": APP_SUBTITLE,
            "colors": CATEGORY_COLORS, "icons": CATEGORY_ICONS}


def pick(value, options, default):
    """Return value if it is a valid choice, otherwise the default (guards against odd URLs)."""
    return value if value in options else default


@app.route("/")
def home():
    districts = list_districts(DF)
    district = pick(request.args.get("district"), districts, districts[0])
    years = list_years(DF, district)
    try:
        year = int(request.args.get("year", years[-1]))
    except ValueError:
        year = years[-1]
    year = pick(year, years, years[-1])
    name = request.args.get("name", "").strip()[:30]

    s = analyse_year(DF, district, year)
    return render_template(
        "home.html", districts=districts, years=years, district=district, year=year, name=name, s=s,
        story=year_story(s), tip=farming_tip(s["category"]),
        chart=bar_chart(MONTHS, s["values"], highlight=s["values"].index(max(s["values"]))),
    )


@app.route("/compare")
def compare():
    all_years = sorted({y for d in list_districts(DF) for y in complete_years(DF, d)})
    try:
        year = int(request.args.get("year", all_years[-1]))
    except ValueError:
        year = all_years[-1]
    year = pick(year, all_years, all_years[-1])
    table = compare_districts(DF, year)
    rows = table.to_dict("records")
    top, bottom = rows[0], rows[-1]
    chart = bar_chart([r["District"] for r in rows], [r["Total (mm)"] for r in rows], highlight=0)
    return render_template("compare.html", years=all_years, year=year, rows=rows, top=top, bottom=bottom, chart=chart)


@app.route("/trends")
def trends():
    districts = list_districts(DF)
    district = pick(request.args.get("district"), districts, districts[0])
    totals = annual_totals(DF, district)
    avg = long_term_average(DF, district)
    rows = []
    for yr, total in totals.items():
        cat, pct = classify_year(float(total), avg)
        rows.append({"year": int(yr), "total": float(total), "pct": pct, "cat": cat})
    chart = line_chart([r["year"] for r in rows], [r["total"] for r in rows], avg)
    return render_template("trends.html", districts=districts, district=district, story=trend_story(district, totals),
                           rows=rows, chart=chart)


@app.route("/upload", methods=["GET", "POST"])
def upload():
    result = None
    if request.method == "POST":
        file = request.files.get("file")
        if not file or not file.filename:
            result = {"error": "Please choose a CSV file first."}
        else:
            try:
                df, problems = load_rainfall(file.stream)
            except Exception:  # unreadable or not a CSV
                result = {"error": "We could not read that file. Please upload a plain CSV."}
            else:
                if df.empty:
                    result = {"error": "No usable rows were found.", "problems": problems[:30]}
                else:
                    d = list_districts(df)[0]
                    yrs = complete_years(df, d) or list_years(df, d)
                    s = analyse_year(df, d, yrs[-1])
                    result = {"rows": len(df), "districts": len(list_districts(df)), "problems": problems[:30],
                              "story": year_story(s)}
    return render_template("upload.html", result=result)


@app.route("/guide")
def guide():
    return render_template("guide.html")


@app.errorhandler(413)
def too_big(_):
    return render_template("upload.html", result={"error": "That file is bigger than 2 MB."}), 413


if __name__ == "__main__":
    app.run(debug=True)
