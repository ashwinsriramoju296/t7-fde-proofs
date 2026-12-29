# d11_p2 - Bahrain airport operator: route coverage scorer

Archetype client: Bahrain airport operator. Country: Bahrain. Industry: Aviation (fusion 2 = Logistics and Freight, fusion 3 = Tourism).

Client stack: airport registry, route schedule, OpenFlights static dataset.

Problem: no ranked coverage view of Bahrain airports and their links.

Code built: service.py (fetch, load_airports, load_routes, bahrain_airports, score, build, CLI) + test_service.py + fixture cuts.

Dataset: OpenFlights airports.dat (7,698 airports) and routes.dat (67,663 routes).
Licence: Open Database License (OpenFlights).
Source airports: https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat
Source routes: https://raw.githubusercontent.com/jpatokal/openflights/master/data/routes.dat
Bahrain airports in data: Bahrain International Airport (BAH), Sheik Isa Air Base.
Bahrain outbound routes (BAH): 84.
Skill used: ponytail (saved account skill).
Thinking skills: parsing, aggregation, scoring, ranking, service exposure.
Key insight: counting airlines per route gives a coverage rank without a model.
Decision made: score airports by distinct destinations/sources; rank links by airline count.
Risk killed: a high-coverage link buried in a flat route list.
MCPs used: GitHub (commit), Notion.
Price: 3,000 BHD.

Run:
```
cd day11/p2_bh_air_route_score
python3 service.py --fetch
python3 service.py --airports airports_fixture.dat --routes routes_fixture.dat
python3 -m unittest test_service -v
```
