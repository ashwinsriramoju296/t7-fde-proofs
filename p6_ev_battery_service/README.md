# Piece 6 - EU manufacturer: EV battery service interval

Client stack: battery cycling data, service planning, cost model.
Problem: service intervals were calendar-based, not capacity-based.

Dataset: Toyota Research Institute battery data portal data.matr.io (inventory #19),
URL https://data.matr.io/10/ (ResValData.zip). Cached real sample: battery_cell.csv (cell ResVal_000072, cycles 1-9).

Thinking skills: capacity trend extraction, linear fade fit, 80% threshold, life prediction,
early-swap cost, service planning, deterministic reporting.

Key insight: linear fade predicts ~69 cycles to 80% capacity; swapping 10 cycles early costs 120 EUR.

Decision driven: swap at predicted life cycle; allow a 10-cycle early swap budget of 120 EUR.

Risk killed: a calendar-based swap that wastes 10 cycles of remaining life.

Price: 6,500 EUR (EU manufacturer).

GTM note: FDE proof for EU manufacturers; no call ask. Cached real sample included.

Run:
```
cd p6_ev_battery_service
python3 -m unittest test_service -v
```
Real result: 7 tests, OK.
```
python3 service.py
```
Real result: predicted_life_cycles 68.78, recommended_swap_cycle 68, early_swap_cost_eur 120.0.