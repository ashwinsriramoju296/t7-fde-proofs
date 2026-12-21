# Track 7 - AI-First FDE - Forward Deployment Engineering proofs

Working code, real datasets, real test runs. No PRD-only pieces. All clients are archetypes.

## Day 1 - 2026-12-20

| Piece | Archetype | Industry | Code | Dataset | Tests |
|---|---|---|---|---|---|
| 1 Integration build | Kuwait refinery | Oil / Offshore | p1_power_api | NASA POWER daily point 29.37N 47.98E | 6/6 pass, HTTP smoke ok |
| 2 Deployment | Bahrain telecom operator | Telecommunication | p2_telco_churn | IBM Telco Customer Churn, 7,043 rows | 5/5 pass |
| 3 Hardening / fix | EU bio instrument lab | Bio Instrumentation | p3_bio_ingest | UCI Cleveland heart disease, 303 rows | 4/4 pass |

## Piece 1 - Kuwait refinery energy telemetry API

- Client stack: historian export, planner spreadsheet, daily NASA POWER pull.
- Problem: missing days (-999) and one very low solar day were silently averaged in.
- Code: `service.py` (snapshot, gaps, anomaly) + `server.py` (stdlib HTTP: /health, /telemetry).
- Real result: 19 days. Solar gaps 20261215..20261219. Temp gaps 20261218..20261219. Solar min 0.4726 on 20261201, max 3.6175 on 20261210, drop 86.9 pct -> low_value_outlier. Mean 2.9105.
- Run: `python3 server.py`, then GET /telemetry. Data: `power.json` from the NASA POWER API.

## Piece 2 - Bahrain telecom operator churn scoring

- Client stack: care queue, billing usage, monthly churn report.
- Problem: no per-ticket risk band or next action before the call ends.
- Code: `service.py` naive Bayes in stdlib, `Dockerfile` for the batch scoring image.
- Real metrics on all 7,043 rows: accuracy 0.7551, precision 0.5269, recall 0.7549.
- Fix made during the build: first version normalised feature counts by both classes together, so every band came out low (recall 0.0). Changed to per-class totals with add-one smoothing. Now 5/5 tests pass.
- Data: fetch with `bash fetch_data.sh` (IBM telco sample CSV).

## Piece 3 - EU bio instrument lab ingest gate

- Client stack: lab LIS export, cold-storage sensor feed, manual QC sheet.
- Problem: rows with missing `ca` or `thal` passed straight into the model set.
- Code: `service.py` require-fields check, range check, hold queue.
- Real result on 303 rows: 297 accepted, 6 held (4 missing ca, 2 missing thal). Range gate rejects chol=999.

## Day 2 - 2026-12-21

| Piece | Archetype | Industry | Code | Dataset | Tests |
|---|---|---|---|---|---|
| 4 Site risk flag | Kuwait offshore operator | Offshore | p4_firms_site_risk | NASA FIRMS (inventory #6), 56 Kuwait hot spots | 7/7 pass |
| 5 Fleet downtime alert | Bahrain logistics operator | Logistics | p5_enginead_fleet | EngineAD (inventory #18), 200 segments (truck 12) | 8/8 pass |
| 6 Service interval | EU manufacturer | Manufacturing | p6_ev_battery_service | data.matr.io (inventory #19), 9 cycles | 7/7 pass |

## Not done (logged FAIL)
- Docker build and Docker Hub push: no docker daemon in the build machine.
- Neon live DB, Grafana dashboard, Sentry monitoring: not set up.
- No public live link. Repo and local HTTP smoke test only.
- HubSpot note, Gmail/Outlook draft, Linear/Jira tickets, Figma diagram: not done.