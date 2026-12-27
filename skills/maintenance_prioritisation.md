# Skill: Asset maintenance prioritisation

Used in d09_p2_bh_fleet_maint.

## What it does
Aggregate per-asset metrics from a tabular dataset, score each asset, rank the
work list, expose it through a small HTTP handler.

## Steps
1. Load CSV rows.
2. Group by asset id.
3. Compute mean score, max score, failure rate per asset.
4. Combine into a priority number with fixed weights.
5. Assign band (high/medium/low) by threshold.
6. Sort descending and add rank.
7. Serve /health, /worklist, /asset via stdlib http.server.

## Guardrails
- Use only stdlib.
- Log row count and asset count.
