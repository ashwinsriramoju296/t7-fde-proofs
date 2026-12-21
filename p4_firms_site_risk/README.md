# Piece 4 - Kuwait offshore operator: site risk flag from NASA FIRMS

Client stack: satellite hot-spot feed, site coordinates, review queue.
Problem: hot spots near offshore platforms were not turned into a per-site risk flag.

Dataset: NASA FIRMS MODIS C6.1 active fire, 24h global CSV (inventory #6),
URL https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_Global_24h.csv
Cached real sample: firms_kw.csv (56 hot spots, Kuwait bbox 28-31N 46-50E, 2026-12-19).

Thinking skills: source triage, geospatial filter, haversine distance, confidence gating,
radius threshold, per-site aggregation, deterministic reporting, review budget.

Key insight: only 3 of 56 regional hot spots fall within 50 km of a platform at confidence >= 30,
so the review queue stays short.

Decision driven: alert the platform operator only when a hotspot is within 50 km and confidence >= 30;
otherwise log for weekly review.

Risk killed: a site-wide shutdown triggered by a distant, low-confidence hot spot.

Price: 4,200 KWD (fixed price, Kuwait offshore operator).

GTM note: FDE proof for Kuwait offshore operators; no call ask. Sample data included;
live FIRMS feed integration is a follow-up.

Run:
```
cd p4_firms_site_risk
python3 -m unittest test_service -v
```
Real result: 7 tests, OK.
```
python3 service.py
```
Real result: hotspots 56, total_flags 3 (P1=3, P2=0).
