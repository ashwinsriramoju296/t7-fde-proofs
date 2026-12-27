# Skill: Baseline vs score health scorer

Used in d09_p3_eu_telecom_anomaly.

## What it does
Score rows with a weighted health score and compare to a simple baseline rule
on the same rows, reporting accuracy for both.

## Steps
1. Fetch or load the dataset.
2. Define a baseline rule (tenure + contract).
3. Define a weighted score with fixed weights.
4. Classify score into bands.
5. Compute accuracy vs actual outcome for both baseline and score.
6. Print row count, avg score, both accuracies.

## Guardrails
- Show baseline and score on the same rows.
- No invented metrics; use real labels.
