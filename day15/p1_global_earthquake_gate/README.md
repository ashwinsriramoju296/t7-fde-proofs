# Earthquake activity gate (Earth Observation / GIS)

## Problem
Earth-observation teams need a quick, explainable read of global seismic
activity, not a black-box score. They want to know how many M4.5+
earthquakes happened in the past week, the largest magnitude, and a simple
activity band.

## Build
A small Python gate that reads the USGS M4.5+ past-week feed, parses each
event, summarizes count, max and average magnitude, and classifies the week
as low / moderate / high. Runs locally with `python gate.py`.

## Tests
15 tests in tests/test_gate.py (pytest). Covers parsing, empty input,
summary stats, classification bands, and a mocked end-to-end run.

## Limit
- Reads public USGS feed only; no predictive model.
- No historical trend or per-region breakdown.
- Network required for a live run; tests use fixtures.
- No hosted endpoint; runs locally.

## Price
EUR 1,500 setup + EUR 200 per month. Buyer: earth-observation / GIS ops
team. Channel: GitHub repo. Includes code, tests, README, and 30 days of
email support.

## Data
USGS M4.5+ Earthquakes, Past Week:
https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson
Number read on 2027-01-01: 78 earthquakes (M4.5+ in the past week).

## Skill
Saved account skill applied: ponytail (smallest change that solves it).
Thinking skills: Problem framing, First-principles decomposition, Data-driven
inference, Edge-case analysis, Risk assessment.
