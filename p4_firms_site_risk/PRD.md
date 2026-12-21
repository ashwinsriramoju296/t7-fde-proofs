# PRD - Kuwait offshore site risk flag (P4)

Client archetype: Kuwait offshore operator. Country: Kuwait. Industry: Offshore.
Dataset: NASA FIRMS MODIS C6.1 (inventory #6).

Problem: hot spots near offshore platforms are not turned into a per-site risk flag.

Scope (v1): load a FIRMS CSV sample, compute haversine distance from each hot spot to each platform,
flag when distance <= 50 km and confidence >= 30. Output per-site flag list and counts.

Out of scope: live feed, alerting channel, multi-sensor fusion.

Success metric: review queue <= 5 flags per day per site; tests pass from fresh clone.

Price: 4,200 KWD.
