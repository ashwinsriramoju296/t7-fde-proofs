import json
import os
import service


def test_load_rows_nonempty():
    rows, raw = service.load_rows()
    assert isinstance(rows, list)
    assert len(rows) > 0
    assert "source" in raw


def test_rows_sorted():
    rows, _ = service.load_rows()
    periods = [r["period"] for r in rows]
    assert periods == sorted(periods)


def test_decision_missing_fallback():
    d = service.decision({"period": "2023-05-01", "value": None, "missing": True})
    assert d["alert"] is False
    assert d["reason"] == "missing_data_carry_forward"
    assert d["value"] is None


def test_decision_breach():
    d = service.decision({"period": "2023-05-01", "value": 5.0, "missing": False}, z=2.5)
    assert d["alert"] is True
    assert "zscore_breach" in d["alerts"]


def test_decision_ok():
    d = service.decision({"period": "2023-05-01", "value": 1.0, "missing": False}, z=0.5)
    assert d["alert"] is False
    assert d["reason"] == "ok"


def test_build_shape():
    res = service.build()
    assert res["rows"] > 0
    assert res["valid_rows"] <= res["rows"]
    assert isinstance(res["breaches"], int)
    assert res["latest_period"] is not None
    assert res["latest_value"] is not None


def test_run_log_written():
    if os.path.exists(service.LOG):
        os.remove(service.LOG)
    service.build()
    assert os.path.exists(service.LOG)
    with open(service.LOG) as f:
        lines = [l for l in f if l.strip()]
    assert len(lines) >= 1
    entry = json.loads(lines[-1])
    assert "run_at" in entry
    assert "breaches" in entry
