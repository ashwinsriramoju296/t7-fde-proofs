# GenAI open-source ecosystem gate (GenAI)

## Problem
AI teams and investors need a simple, explainable read of the size of the
open-source GenAI ecosystem: how many public repositories are tagged
generative-ai, whether the search was complete, and a size band.

## Build
A small Python gate that queries the GitHub search API for repositories tagged
`generative-ai`, reads `total_count`, checks `incomplete_results`, and
classifies the ecosystem as small / growing / large. Runs locally with
`python gate.py`.

## Tests
12 tests in tests/test_gate.py (pytest). Covers total parsing, missing data,
incomplete flag, classification bands and boundaries, and a mocked
end-to-end run.

## Limit
- Counts tagged repositories only; misses untagged GenAI projects.
- GitHub search total can be approximate and rate-limited.
- Network required for a live run; tests use fixtures.
- No hosted endpoint; runs locally.

## Price
EUR 2,000 setup + EUR 300 per month. Buyer: AI / digital product team.
Channel: GitHub repo. Includes code, tests, README, and 30 days of email
support.

## Data
GitHub search: repositories with topic:generative-ai
https://api.github.com/search/repositories?q=topic:generative-ai
Number read on 2027-01-01: 31,076 repositories (incomplete_results: false).

## Skill
Saved account skill applied: ponytail.
Thinking skills: Problem framing, First-principles decomposition, Data-driven
inference, Edge-case analysis, Risk assessment.
