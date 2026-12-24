import re
from base64 import b64decode
from io import BytesIO

import numpy as np
import pandas as pd

from app.app import ROOT, app, forecast, future, stores


def downloads(response):
    links = re.findall(rb"data:text/csv;base64,([^\"]+)", response.data)
    return [pd.read_csv(BytesIO(b64decode(link))) for link in links]


def test_csv_scenario():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.data.count(b"<svg") == 2
    original, calendar = downloads(response)
    assert len(original) == len(calendar) == 42
    calendar["Open"] = 0
    file = BytesIO(calendar.to_csv(index=False).encode())
    result = client.post("/", data={"calendar": (file, "closed.csv")})
    assert result.status_code == 200
    assert downloads(result)[0][["Sales", "Customers"]].eq(0).all().all()
    assert downloads(client.get("/"))[0].equals(original)


def test_invalid_input():
    client = app.test_client()
    assert client.post("/", data={"store": "9999"}).status_code == 400
    assert client.post("/", data={"days": "49"}).status_code == 400
    bad = BytesIO(b"Date,Open\n2015-08-01,3")
    response = client.post("/", data={"calendar": (bad, "bad.csv")})
    assert response.status_code == 400
    assert b"template columns" in response.data


def test_calendar_validation():
    client = app.test_client()
    _, calendar = downloads(client.post("/", data={"days": "7"}))
    duplicate = calendar.copy()
    duplicate.loc[1, "Date"] = duplicate.loc[0, "Date"]
    invalid = calendar.copy()
    invalid.loc[0, "Open"] = 2
    lines = calendar.to_csv(index=False).splitlines()
    extra = "\n".join([lines[0]] + ["extra," + row for row in lines[1:]])

    for csv in [extra, duplicate.to_csv(index=False), invalid.to_csv(index=False)]:
        file = BytesIO(csv.encode())
        response = client.post("/", data={"days": "7", "calendar": (file, "bad.csv")})
        assert response.status_code == 400

    # Dates determine the order even when the uploaded rows are reversed.
    file = BytesIO(calendar.iloc[::-1].to_csv(index=False).encode())
    response = client.post("/", data={"days": "7", "calendar": (file, "valid.csv")})
    assert response.status_code == 200
    assert downloads(response)[0]["Date"].equals(calendar["Date"])


def test_forecast_files():
    ids = pd.read_csv(ROOT / "data/raw/test.csv")["Id"].sort_values().reset_index(drop=True)
    forest = pd.read_csv(ROOT / "reports/forest_test.csv")
    submission = pd.read_csv(ROOT / "reports/submission.csv")
    lstm = pd.read_csv(ROOT / "reports/lstm_test.csv")
    assert ids.is_unique and len(ids) == 41088
    for frame in [submission, lstm]:
        assert list(frame.columns) == ["Id", "Sales"]
        assert frame["Id"].equals(ids)
        assert np.isfinite(frame["Sales"]).all() and frame["Sales"].ge(0).all()
    pd.testing.assert_frame_equal(submission, forest[["Id", "Sales"]])


def test_every_store():
    expected = pd.read_csv(ROOT / "reports/forest_test.csv", parse_dates=["Date"])
    expected = expected.set_index(["Store", "Date"]).sort_index()
    actual = pd.concat([forecast(s, future.loc[s]) for s in stores])
    actual = actual.reset_index().set_index(["Store", "Date"]).sort_index()
    assert expected.index.equals(actual.index)
    assert len(actual) == 41088
    for field in ["Sales", "Customers"]:
        np.testing.assert_allclose(actual[field], expected[field], atol=0.00001)
