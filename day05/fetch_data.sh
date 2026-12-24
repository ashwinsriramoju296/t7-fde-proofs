#!/usr/bin/env bash
# Real data fetch for T7 day 5. Everything below was pulled live on 2026-12-24.
set -e
D="${1:-data}"
mkdir -p "$D"

# MIT-BIH Arrhythmia Database, records 100 / 101 / 102 (PhysioNet, ODC-BY 1.0)
for r in 100 101 102; do
  curl -sfL -o "$D/$r.hea" "https://physionet.org/files/mitdb/1.0.0/$r.hea"
  curl -sfL -o "$D/$r.dat" "https://physionet.org/files/mitdb/1.0.0/$r.dat"
  curl -sfL -o "$D/$r.atr" "https://physionet.org/files/mitdb/1.0.0/$r.atr"
done

# Tox21 (DeepChem published CSV, 7831 compounds)
curl -sfL -o "$D/tox21.csv.gz" "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz"

# PubMedQA (ori_pqal.json, 1000 expert labelled questions)
curl -sfL -o "$D/pqa_ori.json" "https://raw.githubusercontent.com/pubmedqa/pubmedqa/master/data/ori_pqal.json"

echo "done: $D"
