# d13_p2 - Bahrain banking: credit depth gate

Archetype client: Bahrain banking operator. Country: Bahrain. Industry: Banking and Finance.

Problem: domestic credit to private sector (% of GDP) breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py.

Dataset: World Bank FD.AST.PRVT.GD.ZS (domestic credit to private sector, % of GDP), Bahrain, 1990-2024, 35 rows, 26 non-null.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/BHR/indicator/FD.AST.PRVT.GD.ZS
Fetched: see data.json fetched_at.

Real reading: latest 2024 value = 70.5501 (% of GDP); 0 breaches over window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags credit depth outliers without a model.
Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.
Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: data-validation-gate.
Pricing: 3,500 BHD setup + 350 BHD/month.

Buyer line: Bahrain banking operator CFO; gets a per-period credit depth anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D13-P2 Bahrain credit gate, visual: BHD-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day13/p2_bh_credit_depth_gate
python3 service.py
python3 -m pytest -v
```
