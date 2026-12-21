# PRD - Bahrain logistics fleet downtime alert (P5)

Client archetype: Bahrain logistics operator. Country: Bahrain. Industry: Logistics.
Dataset: EngineAD (inventory #18).

Problem: no fleet downtime alert with a fixed review budget.

Scope (v1): load a cached real sample, rank segments by score, alert the top 10%,
report precision and recall at that fixed rate.

Out of scope: live telemetry, multi-vehicle aggregation, repair scheduling.

Success metric: tests pass from fresh clone; precision at 10% alert rate reported.

Price: 3,800 BHD.
