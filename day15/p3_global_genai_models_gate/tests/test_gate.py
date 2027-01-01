from gate import parse_total, parse_incomplete, classify, run

SAMPLE = {"total_count": 31076, "incomplete_results": False, "items": []}


def test_parse_total():
    assert parse_total(SAMPLE) == 31076


def test_parse_total_missing():
    assert parse_total({}) is None


def test_parse_incomplete_false():
    assert parse_incomplete(SAMPLE) is False


def test_parse_incomplete_true():
    assert parse_incomplete({"incomplete_results": True}) is True


def test_classify_small():
    assert classify(1000) == "small"


def test_classify_growing():
    assert classify(8000) == "growing"


def test_classify_large():
    assert classify(25000) == "large"


def test_classify_boundary_growing():
    assert classify(5000) == "growing"


def test_classify_boundary_large():
    assert classify(20000) == "large"


def test_classify_unknown():
    assert classify(None) == "unknown"


def test_run_mocked(monkeypatch):
    import gate
    monkeypatch.setattr(gate, "fetch_search", lambda url: SAMPLE)
    r = run("http://example")
    assert r["band"] == "large"
    assert r["total_repos"] == 31076
    assert r["incomplete"] is False
