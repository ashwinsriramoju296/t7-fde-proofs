"""Bahrain airport and route coverage scorer (archetype).

Reads OpenFlights airports.dat and routes.dat, scores Bahrain airports and
their routes, ranks links by coverage (airline count per route). Exposes a
score() function and a CLI. Pure standard library.
"""
import csv
import json
import os
import urllib.request
import datetime
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
AIRPORTS_DATA = os.path.join(HERE, "airports.dat")
ROUTES_DATA = os.path.join(HERE, "routes.dat")
FIXTURE_AIRPORTS = os.path.join(HERE, "airports_fixture.dat")
FIXTURE_ROUTES = os.path.join(HERE, "routes_fixture.dat")

AIRPORTS_URL = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat"
ROUTES_URL = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/routes.dat"


def fetch():
    for url, path in [(AIRPORTS_URL, AIRPORTS_DATA), (ROUTES_URL, ROUTES_DATA)]:
        with urllib.request.urlopen(url, timeout=120) as r:
            with open(path, "wb") as f:
                f.write(r.read())
    return AIRPORTS_DATA, ROUTES_DATA


def load_airports(path):
    if not path or not os.path.exists(path):
        return []
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if len(row) < 8:
                continue
            try:
                aid = int(row[0])
            except ValueError:
                continue
            iata = row[4].strip().strip('"')
            if iata == "\\N":
                iata = None
            try:
                lat = float(row[6]); lon = float(row[7])
            except ValueError:
                lat = lon = None
            out.append({
                "id": aid,
                "name": row[1].strip().strip('"'),
                "city": row[2].strip().strip('"'),
                "country": row[3].strip().strip('"'),
                "iata": iata,
                "icao": row[5].strip().strip('"'),
                "lat": lat,
                "lon": lon,
                "type": row[12].strip().strip('"') if len(row) > 12 else "",
            })
    return out


def load_routes(path):
    if not path or not os.path.exists(path):
        return []
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if len(row) < 5:
                continue
            src_iata = row[2].strip().strip('"')
            dst_iata = row[4].strip().strip('"')
            try:
                src_id = int(row[3]) if row[3].strip().strip('"') not in ("", "\\N") else None
            except ValueError:
                src_id = None
            try:
                dst_id = int(row[5]) if row[5].strip().strip('"') not in ("", "\\N") else None
            except ValueError:
                dst_id = None
            stops_raw = row[7].strip().strip('"') if len(row) > 7 else "0"
            try:
                stops = int(stops_raw) if stops_raw.isdigit() else 0
            except ValueError:
                stops = 0
            out.append({
                "airline": row[0].strip().strip('"'),
                "airline_id": row[1].strip().strip('"'),
                "src_iata": src_iata,
                "src_id": src_id,
                "dst_iata": dst_iata,
                "dst_id": dst_id,
                "codeshare": row[6].strip().strip('"') if len(row) > 6 else "",
                "stops": stops,
                "equipment": row[8].strip().strip('"') if len(row) > 8 else "",
            })
    return out


def bahrain_airports(airports):
    return [a for a in airports if (a.get("country") or "").lower() == "bahrain"]


def index_airports(airports):
    return {a["id"]: a for a in airports}


def score(airports_path=None, routes_path=None):
    ap_path = airports_path if airports_path is not None else AIRPORTS_DATA
    rt_path = routes_path if routes_path is not None else ROUTES_DATA
    airports = load_airports(ap_path)
    routes = load_routes(rt_path)
    by_id = index_airports(airports)
    bhr = bahrain_airports(airports)
    bhr_ids = {a["id"] for a in bhr}

    airport_stats = []
    for a in bhr:
        out_routes = [r for r in routes if r["src_id"] == a["id"]]
        in_routes = [r for r in routes if r["dst_id"] == a["id"]]
        out_dests = {r["dst_id"] for r in out_routes if r["dst_id"] is not None}
        in_srcs = {r["src_id"] for r in in_routes if r["src_id"] is not None}
        airport_stats.append({
            "id": a["id"],
            "name": a["name"],
            "iata": a["iata"],
            "outbound_routes": len(out_routes),
            "outbound_destinations": len(out_dests),
            "inbound_routes": len(in_routes),
            "inbound_sources": len(in_srcs),
            "coverage_score": len(out_dests) + len(in_srcs),
        })

    link_map = {}
    for r in routes:
        if r["src_id"] in bhr_ids or r["dst_id"] in bhr_ids:
            key = (r["src_id"], r["dst_id"])
            if key not in link_map:
                link_map[key] = {
                    "src_id": r["src_id"], "dst_id": r["dst_id"],
                    "src_iata": r["src_iata"], "dst_iata": r["dst_iata"],
                    "airlines": set(), "stops": r["stops"],
                }
            link_map[key]["airlines"].add(r["airline"])

    links = []
    for v in link_map.values():
        src = by_id.get(v["src_id"], {})
        dst = by_id.get(v["dst_id"], {})
        links.append({
            "src_iata": v["src_iata"],
            "dst_iata": v["dst_iata"],
            "src_name": src.get("name"),
            "dst_name": dst.get("name"),
            "airline_count": len(v["airlines"]),
            "airlines": sorted(v["airlines"]),
            "stops": v["stops"],
            "coverage_rank_score": len(v["airlines"]),
        })
    links.sort(key=lambda x: (-x["coverage_rank_score"], x["src_iata"] or "", x["dst_iata"] or ""))

    return {
        "client": "Bahrain airport and route coverage (archetype)",
        "source_airports": "OpenFlights airports.dat",
        "source_routes": "OpenFlights routes.dat",
        "airports_total": len(airports),
        "routes_total": len(routes),
        "bahrain_airports": airport_stats,
        "links": links[:50],
        "link_count": len(links),
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def build():
    fetch()
    rep = score()
    with open(os.path.join(HERE, "score.json"), "w") as f:
        json.dump(rep, f, indent=2)
    print(f"Bahrain airports: {len(rep['bahrain_airports'])} links: {rep['link_count']}")
    for a in rep["bahrain_airports"]:
        print(f"  {a['iata']}: outbound {a['outbound_routes']} to {a['outbound_destinations']} dests")
    if rep["links"]:
        top = rep["links"][0]
        print(f"  top link {top['src_iata']}->{top['dst_iata']} airlines {top['airline_count']}")
    return rep


def main():
    parser = argparse.ArgumentParser(description="Bahrain airport and route coverage scorer")
    parser.add_argument("--airports", default=None, help="path to airports.dat")
    parser.add_argument("--routes", default=None, help="path to routes.dat")
    parser.add_argument("--fetch", action="store_true", help="download OpenFlights data")
    args = parser.parse_args()
    if args.fetch:
        fetch()
    ap = args.airports or (AIRPORTS_DATA if os.path.exists(AIRPORTS_DATA) else None)
    rt = args.routes or (ROUTES_DATA if os.path.exists(ROUTES_DATA) else None)
    if ap is None or rt is None or not os.path.exists(ap) or not os.path.exists(rt):
        fetch()
        ap = ap or AIRPORTS_DATA
        rt = rt or ROUTES_DATA
    rep = score(ap, rt)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
