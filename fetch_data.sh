#!/usr/bin/env bash
# Real dataset sources for day 1.
curl -sL -o power.json "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN,T2M&community=RE&longitude=47.98&latitude=29.37&start=20261201&end=20261219&format=JSON"
curl -sL -o telco.csv "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
curl -sL -o heart.data "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
