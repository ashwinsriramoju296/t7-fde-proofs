# d09_p1 - Kuwait energy plant operator: live-feed alarm gate

Archetype client: Kuwait energy plant operator. Country: Kuwait. Industry: Oil / Energy Storage.
Client stack: plant historian, operator dashboard, daily NASA POWER pull.
Problem: missing readings (-999) were silently averaged; no per-day alert decision.

Code built: service.py (fetch, load_rows, alarm_decision, fallback, build) + test_service.py.
Dataset: NASA POWER daily, T2M ALLSKY_SFC_SW_DWN RH2M WS2M, Kuwait 29.3759N 47.9774E, last 7 days + today.
Licence: public domain (NASA open data).
URL: https://power.larc.nasa.gov/api/temporal/daily/point
Rows pulled today: 8 (5 valid, 3 missing).
Skill used: skills/live_feed_alarm_gate.md
Thinking skills: threshold design, missing-data handling, fallback logic, alert triage, run logging.
Key insight: 3 of 8 recent days have no data, so the gate must not alert on them.
Decision made: alert only on valid rows that cross a stated threshold; missing rows get fallback.
Risk killed: false alarm from a missing or sentinel reading.
MCPs used: GitHub (commit), Notion (day 9 page).
Price: 4,500 KWD.

Run:
```
cd d09_p1_kw_alarm_gate
python3 service.py
python3 -m unittest test_service -v
```
