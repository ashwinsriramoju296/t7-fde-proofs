#!/usr/bin/env bash
# Real data fetch for Track 7 day 6. Pulled live 2026-12-25.
set -e
D="${1:-data}"
mkdir -p "$D"

# NASA C-MAPSS turbofan (FD001 training trajectories), public mirror
curl -sfL -o "$D/train_FD001.txt" \
  "https://github.com/cyrilli/TurboEngine_Dataset_NASA/raw/refs/heads/master/CMAPSSData/train_FD001.txt"

# IBM Telco Customer Churn (Kaggle register)
curl -sfL -o "$D/telco.csv" \
  "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"

# Hotel Booking Demand (Kaggle register, via tidytuesday mirror)
curl -sfL -o "$D/hotels.csv" \
  "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv"

echo "done: $D"