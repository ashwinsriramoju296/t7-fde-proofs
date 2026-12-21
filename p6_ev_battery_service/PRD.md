# PRD - EU manufacturer EV battery service interval (P6)

Client archetype: EU manufacturer. Country: EU. Industry: Manufacturing.
Dataset: data.matr.io (inventory #19).

Problem: service intervals were calendar-based, not capacity-based.

Scope (v1): load a cached real cell sample, fit linear capacity fade, predict the cycle at which
capacity reaches 80% of initial, recommend a swap cycle, state early-swap cost.

Out of scope: fleet aggregation, BMS integration, warranty terms.

Success metric: tests pass from fresh clone; predicted life and early-swap cost reported.

Price: 6,500 EUR.