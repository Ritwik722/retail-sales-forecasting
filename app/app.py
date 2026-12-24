"""Local Retail forecast dashboard. Run from the project root."""
from base64 import b64encode
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from waitress import serve

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 256_000
model_file = ROOT / "models" / "forest_refit.joblib"
model = joblib.load(model_file)
model[-1].n_jobs = 1
train = pd.read_csv(ROOT / "data/raw/train.csv", parse_dates=["Date"],
                    usecols=["Store", "Date", "Sales", "StateHoliday"],
                    dtype={"StateHoliday": "string"})
history = train.loc[train.Date > train.Date.max().to_datetime64() - np.timedelta64(98, "D")]
history = history.set_index(["Store", "Date"]).sort_index()
del train
future = pd.read_csv(ROOT / "data/processed/test_clean.csv", parse_dates=["Date"],
                     dtype={"StateHoliday": "string"})
future["Open"] = future.OpenEstimate.astype(int)
future["StateHoliday"] = future.StateHoliday.ne("0").astype(int)
future = future.set_index(["Store", "Date"]).sort_index()
stores = sorted(future.index.get_level_values("Store").unique().tolist())
flags = ["Open", "Promo", "StateHoliday", "SchoolHoliday"]
horizons = [7, 14, 28, 42, 48]


def read_plan(file, dates):
    try:
        plan = pd.read_csv(file, dtype=str)
    except (ValueError, UnicodeError, pd.errors.ParserError) as exc:
        raise ValueError("Upload a UTF-8 CSV using the calendar template.") from exc
    # An extra field can make pandas silently use the first column as an index.
    if not isinstance(plan.index, pd.RangeIndex) or set(plan.columns) != {"Date", *flags}:
        raise ValueError("Keep the five template columns unchanged.")
    if sorted(plan.Date.astype(str)) != list(dates.strftime("%Y-%m-%d")):
        raise ValueError("Use every date in the selected period exactly once. Download a fresh template.")
    if not plan[flags].isin(["0", "1"]).all().all():
        raise ValueError("Every calendar flag must be 0 or 1.")
    return plan.sort_values("Date")[flags].astype(int).to_numpy()


def forecast(store, plan):
    """Use the same dates, lags and feature order as Notebook 03."""
    past = history.loc[store]
    dates = plan.index
    x = plan[["Open", "Promo", "SchoolHoliday"]].copy()
    x["DayOfWeek"] = dates.day_of_week + 1
    x["Month"] = dates.month
    x["Day"] = dates.day
    x["Weekend"] = dates.day_of_week >= 5
    x["MonthPart"] = np.minimum((dates.day - 1) // 10, 2)
    x["Holiday"] = plan.StateHoliday
    holidays = pd.concat([past.StateHoliday.ne("0"), x.Holiday.eq(1)])
    days = holidays.index.to_series()
    events = days.where(holidays)
    x["UntilHoliday"] = (events.bfill() - days).dt.days.clip(upper=8).fillna(8)
    x["SinceHoliday"] = (days - events.ffill()).dt.days.clip(upper=8).fillna(8)
    weekly = pd.DataFrame(index=dates)
    for lag in range(49, 105, 7):
        weekly[lag] = past.Sales.reindex(dates.to_numpy() - np.timedelta64(lag, "D")).to_numpy()
    x["Sales49"] = weekly[49]
    x["WeekdayMean"] = weekly.mean(axis=1)
    x["WeekdayMedian"] = weekly.median(axis=1)
    x["ObservedWeeks"] = weekly.count(axis=1)
    values = model.predict(x[model.feature_names_in_].astype("float32")).clip(min=0)
    values[plan.Open == 0] = 0
    result = plan[flags].copy()
    result.insert(0, "Store", store)
    result[["Sales", "Customers"]] = values
    return result


def download(frame):
    data = frame.to_csv(float_format="%.2f").encode()
    return "data:text/csv;base64," + b64encode(data).decode()


@app.errorhandler(413)
def too_large(_error):
    return "CSV too large. Use the supplied calendar template (under 250 KB).", 413


@app.route("/", methods=["GET", "POST"])
def dashboard():
    store = request.form.get("store", str(stores[0]))
    count = request.form.get("days", "42")
    try:
        store, count = int(store), int(count)
    except ValueError:
        return "Enter a numeric store ID and period.", 400
    if store not in stores or count not in horizons:
        return "Select a valid store and forecast period.", 400
    plan = future.loc[store].copy()
    dates = plan.index[:count]
    custom = request.files.get("calendar")
    error = None
    if custom:
        try:
            plan.loc[dates, flags] = read_plan(custom, dates)
        except ValueError as exc:
            error = str(exc)
    result = forecast(store, plan).iloc[:count]
    return render_template(
        "index.html", store=store, stores=stores, count=count, horizons=horizons,
        rows=result, error=error, custom=bool(custom and not error),
        estimates=int(plan.loc[dates, "OpenWasMissing"].sum()),
        template_csv=download(future.loc[store].iloc[:count][flags]),
        forecast_csv=download(result), model_name=model_file.stem,
    ), 400 if error else 200


if __name__ == "__main__":
    print("Retail dashboard at http://127.0.0.1:5080", flush=True)
    serve(app, host="127.0.0.1", port=5080)
