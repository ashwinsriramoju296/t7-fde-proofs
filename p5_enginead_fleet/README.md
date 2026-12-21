# Piece 5 - Bahrain logistics operator: fleet downtime alert

Client stack: vehicle telemetry, anomaly labels, review budget.
Problem: no fleet downtime alert with a fixed review budget.

Dataset: EngineAD vehicle engine anomaly detection (inventory #18),
URL https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/TX13P1.
Cached real sample: enginead_sample.csv (200 segments, truck 12).

Thinking skills: score design, ranking, fixed alert rate, precision measurement,
review budget, recall, deterministic reporting, trade-off statement.

Key insight: at a 10% alert rate (20 segments) precision is 0.25 on this vehicle.

Decision driven: review 20 segments per run; report precision 0.25 to the operator.

Risk killed: an unbounded alert list that exceeds the review budget.

Price: 3,800 BHD (Bahrain logistics operator).

GTM note: FDE proof for Bahrain logistics operators; no call ask. Cached real sample included.

Run:
```
cd p5_enginead_fleet
python3 -m unittest test_service -v
```
Real result: 8 tests, OK.
```
python3 service.py
```
Real result: segments_total 200, reviewed 20, precision_at_alert_rate 0.25.