# d10_p1 - Kuwait industrial-zone operator: air-quality gate

Archetype client: Kuwait industrial-zone operator. Country: Kuwait. Industry: Oil / Petrochemical.
Client stack: plant historian, HSE dashboard, hourly Open-Meteo air quality pull.
Problem: PM spikes were not turned into per-hour exceedance decisions; missing sensors were silently ignored.

Code built: service.py (fetch, load_rows, decision, alarm_decision, build) + test_service.py.
Dataset: Open-Meteo air quality, Kuwait 29.3759N 47.9774E, past 7 days hourly (pm10, pm2_5, CO, NO2, O3).
Licence: CC BY 4.0 (Open-Meteo).
URL: https://air-quality-api.open-meteo.com/v1/air-quality
Skill used: skills/live_feed_alarm_gate.md
Thinking skills: threshold design, missing-data handling, fallback logic, alert triage, run logging.
Key insight: hourly PM2.5 series makes exceedance clusters visible without a model.
Decision made: alert only on valid rows crossing a stated threshold; missing sensors get fallback.
Risk killed: false alarm from a missing or sentinel reading.
MCPs used: GitHub (commit).
Price: 4,800 KWD.

Run:
```
cd day10/p1_kw_air_quality_gate
python3 service.py
python3 -m unittest test_service -v
```
