# d09_p2 - Bahrain yacht / car-yacht asset operator: maintenance prioritisation

Archetype client: Bahrain yacht and car-yacht asset operator. Country: Bahrain. Industry: Yacht / Car-Yacht Dealing and Manufacturing.
Client stack: asset registry, service history, work-order queue.
Problem: no ranked work list; all assets treated equal.

Code built: service.py (load, aggregate, work_list, HTTP handler) + test_service.py.
Dataset: EngineAD (engine anomaly detection), 200 segments, vehicle truck 12.
Licence: open research dataset (EngineAD).
URL: cached sample enginead_sample.csv (from repo p5).
Rows pulled: 200.
Skill used: skills/maintenance_prioritisation.md
Thinking skills: aggregation, scoring weights, ranking, banding, service exposure.
Key insight: one asset aggregates 200 segments, so per-asset scoring beats per-segment noise.
Decision made: rank by combined priority (mean, max, failure rate) and expose via HTTP.
Risk killed: a high-failure asset buried in a flat list.
MCPs used: GitHub (commit), Notion (day 9 page).
Price: 3,800 BHD.

Run:
```
cd d09_p2_bh_fleet_maint
python3 service.py
python3 service.py serve   # HTTP on :8010
python3 -m unittest test_service -v
```
