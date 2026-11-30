---
name: settlements-and-diegetic-cartography
description: Guidelines for believable settlement and port placement plus diegetic, culturally grounded cartography styles (orientation, projection, symbolism, incomplete knowledge). Use when placing cities, ports, and roads, or designing authentic in-world fantasy maps that break generic stereotypes.
allowed-tools: map_design_tools
---

# Settlements and Diegetic Cartography

Two complementary disciplines: grounding every settlement in geography and resources, and designing maps as authentic cultural artifacts rather than sterile 19th-century satellite views.

## When to Use

- Placing cities, towns, forts, ports, and trade roads on a map
- Checking whether a port city is geographically viable
- Moving beyond generic North-up medieval fantasy maps
- Designing in-world narrative, religious, schematic, or navigational maps

## Part 1: Settlement Placement ("Why Is This Here?")

Every settlement needs a concrete reason to exist:

1. **Fresh Water and Agriculture**: Rivers, lakes, and fertile valleys sustain populations and provide transport. (Underground/dwarven mountain settlements are an explicit fantasy exception.)
2. **Trade Routes and Crossroads**: River confluences, caravan intersections, and coastal hubs grow organically into major cities.
3. **Strategic Chokepoints**: Mountain passes, straits, narrow land bridges, and river crossings attract fortresses that evolve into towns.
4. **Natural Resources**: Mines (iron, gold, salt), timber, quarries, or magical loci justify harsh-terrain outposts.
5. **Support Networks**: Never drop a solitary metropolis in empty wilderness. Surround major cities with farmland, satellite villages, market towns, and road networks.
6. **Port City Criteria** (audit via `scripts/settlement_and_port_scorer.py`):
   - **Sheltered**: Located inside a bay, harbor, inlet, or slightly inland on a navigable river/estuary, not on an exposed cliff or wave-battered peninsula tip.
   - **Deep Water**: Free of shallow shoals or ship-wrecking reefs.
   - **Ice-Free Year-Round**: Preferred over frozen coastlines whenever a warmer nearby site exists.

## Part 2: Diegetic Cartography: The Map Is Not the Territory

Most published fantasy maps look identical: 1800s trigonometric precision dressed in medieval ink, with North at the top (96%). Match map style to the mapmaker's technology, culture, and purpose:

- **Navigation Technology Dictates Form**:
  - Wave-swell stick charts (Marshall Islands) for island navigators.
  - Tactile carved wooden coastline maps (East Greenland Inuit).
  - Mercator-style straight-line sailing charts require longitude tracking (marine chronometer era).
- **Alternative Orientations**:
  - East/Sunrise at top (medieval European Mappa Mundi).
  - South at top (ancient Egypt, following the Nile's flow).
  - Polar projection (e.g., Dune's Arrakis) or cultural radial directions (e.g., Discworld's Hubward/Rimward).
- **Schematic and Narrative Priority**:
  - Road-network schematics (Peutinger Table, London Tube map) prioritize sequence and travel distance over geographic shape.
  - Religious/philosophical maps (T-and-O, Hereford Mappa Mundi, Tabula Rogeriana) center sacred cities (Jerusalem, Mecca) or symbolic rivers.
- **Political and Perspective Distortion**:
  - Maps assert territorial claims, exaggerate imperial roads, leave rival or unexplored lands blank ("terra incognita"), or differ depending on who commissioned them.

## Gotchas

- Keep naming conventions linguistically consistent within each cultural region.
- Do not clutter a story map with every hamlet; match POI density to narrative or gameplay utility.
- Consult `references/diegetic_cartography_archetypes.md` before choosing a visual cartographic frame.
