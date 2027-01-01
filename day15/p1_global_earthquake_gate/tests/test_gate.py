import json
from gate import parse_quakes, summarize, classify, run

SAMPLE = {"features": [
    {"properties": {"mag": 5.0, "place": "A", "time": 1}},
    {"properties": {"mag": 6.2, "place": "B", "time": 2}},
    {"properties": {"mag": 4.6, "place": "C", "time": 3}},
]}


def test_parse_quakes_count():
    assert len(parse_quakes(SAMPLE)) == 3


def test_parse_quakes_mag():
    assert parse_quakes(SAMPLE)[1]["mag"] == 6.2


def test_parse_empty():
    assert parse_quakes({"features": []}) == []


def test_parse_missing_features():
    assert parse_quakes({}) == []


def test_summarize_count():
    assert summarize(parse_quakes(SAMPLE))["count"] == 3


def test_summarize_max():
    assert summarize(parse_quakes(SAMPLE))["max_mag"] == 6.2


def test_summarize_avg():
    assert summarize(parse_quakes(SAMPLE))["avg_mag"] == round((5.0 + 6.2 + 4.6) / 3, 3)


def test_summarize_strong():
    assert summarize(parse_quakes(SAMPLE))["strong_count"] == 1


def test_classify_low():
    assert classify(10, 5.0) == "low"


def test_classify_moderate_count():
    assert classify(60, 5.0) == "moderate"


def test_classify_moderate_mag():
    assert classify(10, 6.1) == "moderate"


def test_classify_high_mag():
    assert classify(10, 7.5) == "high"


def test_classify_high_count():
    assert classify(120, 5.0) == "high"


def test_classify_unknown():
    assert classify(0, None) == "unknown"


def test_run_mocked(monkeypatch):
    import gate
    monkeypatch.setattr(gate, "fetch_feed", lambda url: SAMPLE)
    r = run("http://example")
    assert r["band"] == "moderate"
    assert r["count"] == 3
    assert r["max_mag"] == 6.2
