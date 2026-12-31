# Track 7 - Day 13 - AI-First FDE proofs

Three forward-deployed engineering proofs for day 13 of the 20-day portfolio.

| Piece | Country | Industry | Dataset | Tests |
|---|---|---|---|---|
| p1_kw_health_spend_gate | Kuwait | Healthcare | World Bank SH.XPD.CHEX.GD.ZS | 7/7 |
| p2_bh_credit_depth_gate | Bahrain | Banking and Finance | World Bank FD.AST.PRVT.GD.ZS | 7/7 |
| p3_mc_tourism_arrivals_gate | Monaco | Tourism and Hospitality | World Bank ST.INT.ARVL | 7/7 |

Each piece: simulated client environment, real code, tests passing, real data cited with source and timestamp, pricing in local currency (KWD/BHD/EUR), buyer line, FDC creative asset reference.

Skill used: ponytail (saved account skill).

One-line outcomes:
- p1: Kuwait health spend anomaly gate flags 1 breach over 2000-2024 (z threshold 2.0), 24 valid rows, carry-forward on 1 missing.
- p2: Bahrain credit depth anomaly gate: 0 breaches over 1990-2024, 26 valid rows, carry-forward on 9 missing.
- p3: Monaco tourism arrivals anomaly gate flags 1 breach over 1990-2024, 26 valid rows, carry-forward on 9 missing.

Test command:
```
cd day13/p1_kw_health_spend_gate && python3 -m pytest -v
cd day13/p2_bh_credit_depth_gate && python3 -m pytest -v
cd day13/p3_mc_tourism_arrivals_gate && python3 -m pytest -v
```
