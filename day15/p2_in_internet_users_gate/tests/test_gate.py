from gate import parse_series, latest, previous, trend, classify, run

SAMPLE = [None, [
    {"date": "2022", "value": 55.9},
    {"date": "2023", "value": 60.25},
    {"date": "2024", "value": 64.94},
]]


def test_parse_series_count():
    assert len(parse_series(SAMPLE)) == 3


def test_parse_series_skips_null():
    data = [None, [{"date": "2024", "value": None}, {"date": "2023", "value": 60.0}]]
    assert len(parse_series(data)) == 1


def test_latest_year():
    s = parse_series(SAMPLE)
    assert latest(s)["year"] == "2024"


def test_latest_value():
    s = parse_series(SAMPLE)
    assert latest(s)["value"] == 64.94


def test_previous_year():
    s = parse_series(SAMPLE)
    assert previous(s)["year"] == "2023"


def test_trend_rising():
    s = parse_series(SAMPLE)
    assert trend(s) == "rising"


def test_trend_flat():
    data = [None, [{"date": "2023", "value": 50.0}, {"date": "2024", "value": 50.5}]]
    assert trend(parse_series(data)) == "flat"


def test_classify_low():
    assert classify(30.0) == "low"


def test_classify_moderate():
    assert classify(55.0) == "moderate"


def test_classify_high():
    assert classify(80.0) == "high"


def test_classify_unknown():
    assert classify(None) == "unknown"


def test_run_mocked(monkeypatch):
    import gate
    monkeypatch.setattr(gate, "fetch_data", lambda country: SAMPLE)
    r = run("IND")
    assert r["band"] == "moderate"
    assert r["latest_pct"] == 64.94
    assert r["trend"] == "rising"
    assert r["latest_year"] == "2024"
