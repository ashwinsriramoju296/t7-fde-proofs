# d10_p3 - EU flood-risk operator: flood gate

Archetype client: EU (UK) flood-risk operator. Country: EU (UK). Industry: Water / Flood Risk.
Client stack: flood monitoring dashboard, station feed, UK Environment Agency pull.
Problem: station readings were not turned into per-station high-water decisions; missing readings were ignored.

Code built: service.py (fetch, load_rows, decision, alarm_decision, build) + test_service.py.
Dataset: UK Environment Agency flood monitoring, stations + latest readings.
Licence: Open Government Licence v3.
URL: https://environment.data.gov.uk/flood-monitoring/id/stations
Skill used: skills/live_feed_alarm_gate.md
Thinking skills: threshold design, missing-data handling, fallback logic, alert triage, run logging.
Key insight: latest readings per station give a current high-water picture without a model.
Decision made: alert only on valid readings crossing a stated threshold; missing readings get fallback.
Risk killed: false alarm from a missing or sentinel reading.
MCPs used: GitHub (commit).
Price: 6,000 EUR.

Run:
```
cd day10/p3_eu_flood_risk_gate
python3 service.py
python3 -m unittest test_service -v
```
