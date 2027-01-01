# d14_p2 - Netherlands marine: wave height gate

Archetype client: Netherlands offshore marine operator. Country: Netherlands. Industry: Marine/Luxury.

Problem: high wave days were not flagged per period for marine ops.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py + server.py.

Dataset: Open-Meteo Marine wave_height_max (daily maximum wave height), North Sea point 52.5N 4.0E, 2023-05-01 to 2023-05-25, 25 rows, 0 missing.
License: Open-Meteo (CC BY 4.0).
Source: https://marine-api.open-meteo.com/v1/marine

Real reading: see run_log.jsonl.

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags high-wave days without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: 14 (Marine/Luxury).

Pricing: 4,500 EUR setup + 450 EUR/month.

Buyer line: Netherlands offshore marine operator COO; gets a per-period wave height anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D14-P2 Netherlands marine gate, visual: EUR-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day14/p2_nl_northsea_wave_gate
python3 service.py
python3 -m pytest -v
```

Simulated client stack: start.sh runs server.py and curls /health. Docker: BLOCKED-TOOL (no docker daemon).
