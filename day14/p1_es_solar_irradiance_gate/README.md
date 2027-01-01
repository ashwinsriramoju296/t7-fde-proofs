# d14_p1 - Spain solar: irradiance gate

Archetype client: Spain solar PV operator. Country: Spain. Industry: Energy.

Problem: low solar irradiance days and missing readings were not flagged per period.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py + server.py.

Dataset: NASA POWER ALLSKY_SFC_SW_DWN (all-sky surface shortwave downward irradiance), Madrid 40.4168N 3.7038W, 2023-05-01 to 2023-05-25, 25 rows, 0 missing.
License: NASA POWER (public, no key).
Source: https://power.larc.nasa.gov/api/temporal/daily/point

Real reading: see run_log.jsonl (latest period value, breach count).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags low-solar days without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: 3 (Energy).

Pricing: 4,500 EUR setup + 450 EUR/month.

Buyer line: Spain solar PV operator CFO; gets a per-period solar irradiance anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D14-P1 Spain solar gate, visual: EUR-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day14/p1_es_solar_irradiance_gate
python3 service.py
python3 -m pytest -v
```

Simulated client stack: start.sh runs server.py and curls /health. Docker: BLOCKED-TOOL (no docker daemon).
