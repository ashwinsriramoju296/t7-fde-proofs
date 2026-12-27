# d09_p3 - EU telecom / 5G operator: subscriber health scorer

Archetype client: EU telecom / 5G operator. Country: EU (Monaco). Industry: Telecommunication / 5G / Radar Systems.
Client stack: CRM export, billing, retention report.
Problem: no per-subscriber health score; baseline rule only.

Code built: service.py (fetch, load, baseline, score, classify, metrics, build) + test_service.py.
Dataset: IBM Telco Customer Churn, 7,043 rows.
Licence: IBM sample data, public.
URL: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
Rows pulled today: 7,043.
Skill used: skills/health_scorer.md
Thinking skills: baseline design, feature weighting, classification, metric comparison, row-level audit.
Key insight: baseline and score are shown on the same rows, so the lift is visible.
Decision made: keep both baseline and score in output for audit.
Risk killed: a black-box score with no baseline to compare.
MCPs used: GitHub (commit), Notion (day 9 page).
Price: 9,500 EUR.

Run:
```
cd d09_p3_eu_telecom_anomaly
python3 service.py
python3 -m unittest test_service -v
```
