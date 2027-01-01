# Internet users connectivity gate (Telecommunication)

## Problem
Telecom operators and regulators need a simple, explainable read of national
internet connectivity: the latest internet-users share of population, its
trend, and a low / moderate / high band.

## Build
A small Python gate that reads the World Bank internet-users indicator for a
country, parses the yearly series, reports the latest year and value, the
trend (rising / flat / falling), and a connectivity band. Runs locally with
`python gate.py` (default country India).

## Tests
13 tests in tests/test_gate.py (pytest). Covers parsing, null handling,
latest/previous selection, trend, classification bands, and a mocked
end-to-end run.

## Limit
- Uses one World Bank indicator only.
- No sub-national or operator-level data.
- Network required for a live run; tests use fixtures.
- No hosted endpoint; runs locally.

## Price
EUR 1,800 setup + EUR 250 per month. Buyer: telecom operator / regulator.
Channel: GitHub repo. Includes code, tests, README, and 30 days of email
support.

## Data
World Bank indicator IT.NET.USER.ZS (individuals using the internet, % of
population), India, 2020-2024:
https://api.worldbank.org/v2/country/IND/indicator/IT.NET.USER.ZS?format=json
Number read on 2027-01-01: 64.94% of population in 2024 (60.25% in 2023).

## Skill
Saved account skill applied: ponytail.
Thinking skills: Problem framing, First-principles decomposition, Data-driven
inference, Edge-case analysis, Risk assessment.
