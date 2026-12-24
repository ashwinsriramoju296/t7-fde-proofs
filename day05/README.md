# Track 7 — AI-First FDE — Day 5 (2026-12-24)

Three forward-deployed builds for three buyers. Real datasets from the locked
26, pure Python standard library (a client ingest box has no numpy), tests run
from a fresh clone with no network.

| Piece | Country | Buyer archetype | Dataset | What it does |
|---|---|---|---|---|
| P13 | Kuwait | private hospital group, 3 sites, 400 beds | MIT-BIH Arrhythmia (record 100) | ECG ingest gate: window to a nurse-queue tier (P1/P2/P3) |
| P14 | Bahrain | generic pharma safety desk, 12 assays | Tox21 (100 compound real excerpt of 7831) | compound screen with rare-endpoint weighting and a deprioritise shortlist |
| P15 | EU | clinical evidence desk, 8 questions in the repo subset | PubMedQA ori_pqal (real excerpt of 1000) | grounded evidence retrieval, abstains instead of guessing |

## Measured on real data (2026-12-24)

ECG gate, full 1805.6 s records, sensitivity and precision against MIT-BIH beat annotations, 150 ms tolerance:

| Record | Annotated beats | Detected | Sensitivity | Precision |
|---|---|---|---|---|
| 100 | 2240 | 2272 | 0.9996 | 0.9855 |
| 101 | 1862 | 1866 | 0.9984 | 0.9962 |
| 102 | 2131 | 2186 | 0.9995 | 0.9744 |

Tox21, 100 compound excerpt of the 7831: 12 assays, 9 compounds hit 3 or more endpoints.
Rarest endpoints carry the most weight (NR-AR-LBD prevalence 0.0192 vs NR-AhR 0.1679 on the full file).
Top of the shortlist: TOX27695 (5 positives of 10 labelled, risk 12.04), TOX958 (5 of 11, 11.59).
On the larger 300 compound slice the same code flagged 34 compounds and put TOX811 (6 of 7) on top.

PubMedQA, 8 question excerpt: retrieval gold coverage 0.37 vs first-sentences baseline 0.2995, lift +0.0705.
On the 60 question slice: 0.3574 vs 0.3193, lift +0.0381. Lift is small because gold coverage saturates.
Decisions in the 8: 4 yes, 3 no, 1 maybe. The service returns evidence and abstains on the decision.

## Run

```
python3 -m unittest discover -s tests      # 18 tests, no network
bash fetch_data.sh raw && python3 make_excerpts.py raw data
python3 full_record_eval.py data            # full record sensitivity and precision
python3 tox_screen.py data/tox21_100.csv
```

## Honest limits

- Gate tiers are tuned on MIT-BIH records 100 to 102 only. No Kuwait patient data was seen.
- The QRS detector is a Pan-Tompkins style energy detector with a local threshold. It is not cleared for clinical use and it is labelled a prototype.
- PubMedQA coverage lift is small because gold coverage saturates as sentence count rises. Retrieval orders evidence, it does not answer.
- No hosted endpoint: no Docker daemon and no public URL on this machine, so the API is a local CLI. BLOCKED-TOOL, logged once.

## Data files

The data files are built from the real sources, not committed:
`bash fetch_data.sh raw && python3 make_excerpts.py raw data`.
That writes `data/mitdb100_6s.json` (6 s of record 100, lead MLII, with its annotated beats),
`data/tox21_100.csv` (first 100 rows, 12 assays) and `data/pqa_8q.json` (8 questions with contexts).
`full_record_eval.json` (the table above) is committed.
Without those files the data tests skip with a message, so the suite always runs.

## Data provenance

- MIT-BIH Arrhythmia Database v1.0.0, PhysioNet, https://physionet.org/files/mitdb/1.0.0/
- Tox21, DeepChem, https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz
- PubMedQA, https://raw.githubusercontent.com/pubmedqa/pubmedqa/master/data/ori_pqal.json
