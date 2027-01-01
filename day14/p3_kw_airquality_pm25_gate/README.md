# d14_p3 - Kuwait air quality: PM2.5 gate

Archetype client: Kuwait air quality / public health operator. Country: Kuwait. Industry: Bio/Medical/Water.

Problem: high PM2.5 days were not flagged per period for health ops.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py + server.py.

Dataset: Open-Meteo Air Quality PM2.5 (hourly aggregated to daily mean), Kuwait City 29.3759N 47.9774E, 2023-05-01 to 2023-05-22, 22 rows, 0 missing.
License: Open-Meteo (CC BY 4.0).
Source: https://air-quality-api.open-meteo.com/v1/air-quality

Real reading: see run_log.jsonl.

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags high-PM2.5 days without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: 57 (Bio/Medical/Water).

Pricing: 4,500 KWD setup + 450 KWD/month.

Buyer line: Kuwait air quality operator CFO; gets a per-period PM2.5 anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D14-P3 Kuwait air quality gate, visual: KWD-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day14/p3_kw_airquality_pm25_gate
python3 service.py
python3 -m pytest -v
```

Simulated client stack: start.sh runs server.py and curls /health. Docker: BLOCKED-TOOL (no docker daemon).
