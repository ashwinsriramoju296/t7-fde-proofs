# d10_p2 - Bahrain port and marine operator: marine gate

Archetype client: Bahrain port and marine operator. Country: Bahrain. Industry: Maritime / Port.
Client stack: port operations desk, marine sensor feed, hourly Open-Meteo marine pull.
Problem: wave and sea-temperature spikes were not turned into per-hour exceedance decisions.

Code built: service.py (fetch, load_rows, decision, alarm_decision, build) + test_service.py.
Dataset: Open-Meteo marine, Bahrain 26.0667N 50.5577E, past 7 days hourly (wave height, sea surface temperature, wind wave height).
Licence: CC BY 4.0 (Open-Meteo).
URL: https://marine-api.open-meteo.com/v1/marine
Skill used: skills/live_feed_alarm_gate.md
Thinking skills: threshold design, missing-data handling, fallback logic, alert triage, run logging.
Key insight: hourly wave height series exposes unsafe windows for small craft.
Decision made: alert only on valid rows crossing a stated threshold; missing sensors get fallback.
Risk killed: false alarm from a missing or sentinel reading.
MCPs used: GitHub (commit).
Price: 3,200 BHD.

Run:
```
cd day10/p2_bh_marine_port_gate
python3 service.py
python3 -m unittest test_service -v
```
