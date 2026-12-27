# Day 9 - Track 7 - AI-First FDE - 3 proofs (2026-12-27)

Three engineering proofs, working code, real datasets, real test runs.

| Piece | Folder | Archetype | Country | Industry | Dataset | Rows | Tests |
|---|---|---|---|---|---|---|---|
| P1 | d09_p1_kw_alarm_gate | Kuwait energy plant operator | Kuwait | Oil / Energy Storage | NASA POWER daily | 8 (5 valid) | 5/5 |
| P2 | d09_p2_bh_fleet_maint | Bahrain yacht / car-yacht asset operator | Bahrain | Yacht / Car-Yacht | EngineAD | 200 | 5/5 |
| P3 | d09_p3_eu_telecom_anomaly | EU telecom / 5G operator | EU (Monaco) | Telecommunication / 5G | IBM Telco Churn | 7,043 | 5/5 |

## Piece 1 - Kuwait live-feed alarm gate
- Thresholds: heat 35 C, low solar 1.0, high wind 8.0 m/s.
- Real reading: 13.23 C on 2026-12-24. Missing rows: 3 (fallback).
- Alerts: 0. Pulled at 2026-12-27.
- Skill: skills/live_feed_alarm_gate.md

## Piece 2 - Bahrain fleet maintenance prioritisation
- Assets: 1 (truck 12), priority 1.301, band medium.
- HTTP: /health, /worklist, /asset.
- Skill: skills/maintenance_prioritisation.md

## Piece 3 - EU telecom health scorer
- Baseline accuracy: 0.6338. Score accuracy: 0.5667. Avg score: 45.8.
- 7,043 rows, 1,869 churned, 5,174 retained.
- Skill: skills/health_scorer.md

## Limits
- No hosted endpoint: BLOCKED-TOOL (no Docker daemon or public URL).
- Thresholds are rule-based.
