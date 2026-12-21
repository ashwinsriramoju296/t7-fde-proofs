"""Kuwait offshore operator (archetype) site risk flag from NASA FIRMS hotspots.

Source data: NASA FIRMS MODIS C6.1 active fire, 24h global CSV (inventory #6),
filtered to a Kuwait bbox (28-31 N, 46-50 E). Pure stdlib.
"""
import csv
import json
import math
from dataclasses import dataclass, asdict

DEFAULT_RADIUS_KM = 50.0
MIN_CONFIDENCE = 30

SITES = [
    {"id": "P1", "name": "Kuwait offshore platform A", "lat": 29.37, "lon": 47.98},
    {"id": "P2", "name": "Kuwait offshore platform B", "lat": 29.80, "lon": 48.50},
]


def load(path="firms_kw.csv"):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


@dataclass
class Hotspot:
    lat: float
    lon: float
    acq_date: str
    acq_time: str
    confidence: int
    frp: float
    brightness: float


def parse(rows):
    out = []
    for r in rows:
        try:
            out.append(Hotspot(
                lat=float(r["latitude"]), lon=float(r["longitude"]),
                acq_date=r["acq_date"], acq_time=r["acq_time"],
                confidence=int(float(r["confidence"])),
                frp=float(r["frp"]), brightness=float(r["brightness"]),
            ))
        except (ValueError, KeyError):
            continue
    return out


def site_flags(site, hotspots, radius_km=DEFAULT_RADIUS_KM, min_conf=MIN_CONFIDENCE):
    flags = []
    for h in hotspots:
        d = haversine_km(site["lat"], site["lon"], h.lat, h.lon)
        if d <= radius_km and h.confidence >= min_conf:
            flags.append({"site": site["id"], "distance_km": round(d, 2), "hotspot": asdict(h)})
    flags.sort(key=lambda x: x["distance_km"])
    return flags


def risk_report(path="firms_kw.csv", radius_km=DEFAULT_RADIUS_KM, min_conf=MIN_CONFIDENCE):
    rows = load(path)
    hs = parse(rows)
    sites_out = {}
    total_flags = 0
    for s in SITES:
        f = site_flags(s, hs, radius_km, min_conf)
        sites_out[s["id"]] = {"site": s, "flags": f, "flag_count": len(f)}
        total_flags += len(f)
    return {
        "client": "Kuwait offshore operator (archetype)",
        "source": "NASA FIRMS MODIS C6.1, Kuwait bbox 28-31N 46-50E, 2026-12-19",
        "hotspots_total": len(hs),
        "radius_km": radius_km,
        "min_confidence": min_conf,
        "sites": sites_out,
        "total_flags": total_flags,
        "max_flags_per_site": max((v["flag_count"] for v in sites_out.values()), default=0),
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "firms_kw.csv"
    print(json.dumps(risk_report(path), indent=2))
