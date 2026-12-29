"""Kuwait grid load and emissions gate (archetype).

Reads the Ember monthly electricity dataset, filters Kuwait total generation
rows, computes month-on-month change in generation (TWh) and emissions
(MtCO2e), flags a stated surge threshold, carries forward on missing months,
and appends every run to a JSONL run log. Pure standard library.
"""
import csv
import json
import os
import urllib.request
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "ember_kw_total.json")
LOG = os.path.join(HERE, "run_log.jsonl")

SOURCE_URL = "https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv"
SUGGESTED_URL = "https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/monthly_full_release_long_format.csv"

THRESH_MOM_PCT = 5.0
AREA = "Kuwait"
SOURCE_NAME = "Total generation"


def fetch_url():
    return SOURCE_URL


def fetch():
    with urllib.request.urlopen(SOURCE_URL, timeout=120) as r:
        text = r.read().decode("utf-8")
    reader = csv.DictReader(text.splitlines())
    rows = []
    for rec in reader:
        if rec.get("Area") != AREA:
            continue
        if rec.get("Electricity source") != SOURCE_NAME:
            continue
        date = (rec.get("Date") or "")[:7]
        gen_raw = (rec.get("Generation (TWh)") or "").strip()
        em_raw = (rec.get("Emissions (MtCO2e)") or "").strip()
        ei_raw = (rec.get("Emissions intensity (gCO2e/kWh)") or "").strip()
        rows.append({
            "date": date,
            "generation_twh": float(gen_raw) if gen_raw else None,
            "emissions_mtco2e": float(em_raw) if em_raw else None,
            "emissions_intensity_gco2_kwh": float(ei_raw) if ei_raw else None,
        })
    rows.sort(key=lambda x: x["date"])
    if not rows:
        raise ValueError("short or empty feed")
    with open(DATA, "w") as f:
        json.dump(rows, f)
    return rows


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    if isinstance(raw, dict):
        raw = raw.get("rows", raw.get("data", []))
    if not isinstance(raw, list):
        return []
    rows = []
    for r in raw:
        if not isinstance(r, dict):
            continue
        gen = r.get("generation_twh", r.get("generation"))
        em = r.get("emissions_mtco2e", r.get("emissions"))
        gen = None if gen in (None, "") else float(gen)
        em = None if em in (None, "") else float(em)
        missing = []
        if gen is None:
            missing.append("generation")
        if em is None:
            missing.append("emissions")
        rows.append({
            "date": r.get("date"),
            "generation_twh": gen,
            "emissions_mtco2e": em,
            "missing": missing,
        })
    return rows


def _mom_pct(curr, prev):
    if curr is None or prev is None or prev == 0:
        return None
    return round((curr - prev) / prev * 100.0, 4)


def decision(row, prev_gen=None, prev_em=None):
    gen = row.get("generation_twh")
    em = row.get("emissions_mtco2e")
    missing = row.get("missing", [])
    if gen is None or em is None:
        g = gen if gen is not None else prev_gen
        e = em if em is not None else prev_em
        return {
            "date": row.get("date"),
            "generation_twh": g,
            "emissions_mtco2e": e,
            "gen_mom_pct": None,
            "em_mom_pct": None,
            "alert": False,
            "reason": "missing_data_fallback",
            "alerts": ["missing_data_fallback"],
        }
    gen_pct = _mom_pct(gen, prev_gen)
    em_pct = _mom_pct(em, prev_em)
    alerts = []
    if gen_pct is not None and gen_pct >= THRESH_MOM_PCT:
        alerts.append("generation_surge")
    if em_pct is not None and em_pct >= THRESH_MOM_PCT:
        alerts.append("emissions_surge")
    return {
        "date": row.get("date"),
        "generation_twh": gen,
        "emissions_mtco2e": em,
        "gen_mom_pct": gen_pct,
        "em_mom_pct": em_pct,
        "alert": bool(alerts),
        "reason": ",".join(alerts) or "ok",
        "alerts": alerts,
    }


def build():
    raw = fetch()
    rows = load_rows(raw)
    prev_gen = None
    prev_em = None
    decs = []
    for r in rows:
        d = decision(r, prev_gen, prev_em)
        decs.append(d)
        if r["generation_twh"] is not None:
            prev_gen = r["generation_twh"]
        if r["emissions_mtco2e"] is not None:
            prev_em = r["emissions_mtco2e"]
    valid = [r for r in rows if not r["missing"]]
    latest = None
    for r in reversed(rows):
        if not r["missing"]:
            latest = r
            break
    max_gen_pct = None
    for d in decs:
        if d["gen_mom_pct"] is not None and (max_gen_pct is None or d["gen_mom_pct"] > max_gen_pct):
            max_gen_pct = d["gen_mom_pct"]
    res = {
        "client": "Kuwait grid operator (archetype)",
        "source": "Ember monthly electricity data, Kuwait total generation",
        "licence": "CC BY 4.0 (Ember)",
        "url": SOURCE_URL,
        "suggested_url": SUGGESTED_URL,
        "rows": len(rows),
        "valid_rows": len(valid),
        "missing_rows": len(rows) - len(valid),
        "threshold_pct": THRESH_MOM_PCT,
        "alerts": sum(1 for d in decs if d["alert"]),
        "max_gen_mom_pct": max_gen_pct,
        "latest_date": (latest["date"] if latest else None),
        "latest_generation_twh": (latest["generation_twh"] if latest else None),
        "latest_emissions_mtco2e": (latest["emissions_mtco2e"] if latest else None),
        "decisions": decs[:5],
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    entry = {
        "run_at": res["pulled_at"],
        "rows": res["rows"],
        "valid_rows": res["valid_rows"],
        "missing_rows": res["missing_rows"],
        "threshold_pct": res["threshold_pct"],
        "alerts": res["alerts"],
        "max_gen_mom_pct": res["max_gen_mom_pct"],
        "latest_date": res["latest_date"],
        "latest_generation_twh": res["latest_generation_twh"],
        "latest_emissions_mtco2e": res["latest_emissions_mtco2e"],
    }
    with open(LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Kuwait grid rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} alerts: {res['alerts']}")
    if latest:
        print(f"  latest {latest['date']} gen {latest['generation_twh']} TWh "
              f"emissions {latest['emissions_mtco2e']} MtCO2e")
    return res


if __name__ == "__main__":
    build()
