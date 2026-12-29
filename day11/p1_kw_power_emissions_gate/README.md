# d11_p1 - Kuwait grid operator: load and emissions gate

Archetype client: Kuwait grid operator. Country: Kuwait. Industry: Electric Power and Utilities (fusion 2 = Manufacturing, fusion 3 = Aerospace).

Client stack: grid historian, emissions ledger, monthly Ember electricity pull.

Problem: monthly load and emissions surges were not turned into per-month decisions; missing months were silently carried.

Code built: service.py (fetch, load_rows, decision, build) + test_service.py.

Dataset: Ember monthly electricity data, Kuwait, Total generation, 95 monthly rows (2018-01 to 2025-11).
Licence: CC BY 4.0 (Ember).
Suggested source: https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/monthly_full_release_long_format.csv (redirects)
Actual source: https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv
Skill used: ponytail (saved account skill).
Thinking skills: threshold design, missing-data handling, fallback logic, month-on-month change, run logging.
Key insight: month-on-month generation and emissions deltas expose surge months without a model.
Decision made: flag a month when generation or emissions rises >= 5% month-on-month; missing months use carry-forward fallback.
Risk killed: false surge from a missing or sentinel reading.
MCPs used: GitHub (commit), Notion.
Price: 4,500 KWD.

Run:
```
cd day11/p1_kw_power_emissions_gate
python3 service.py
python3 -m unittest test_service -v
```
