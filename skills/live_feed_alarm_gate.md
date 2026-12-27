# Skill: Live-feed alarm gate

Used in d09_p1_kw_alarm_gate.

## What it does
Pull a real public feed on each run, apply a stated threshold, write an alert
decision per row, and use a fallback when a reading is missing.

## Steps
1. Fetch the feed with urllib (stdlib only).
2. Store the raw payload next to the code.
3. Parse rows; mark missing values (-999 or null).
4. For each row apply the threshold and record alert true/false with reason.
5. For missing rows, set alert false and reason "missing_data_fallback".
6. Keep the latest valid reading for display.
7. Write a JSON log with row count, valid count, missing count, alerts, timestamp.

## Guardrails
- Never invent a reading. If missing, report fallback.
- Print real reading, timestamp and row count.
