---
name: world-map-7-levels
description: Step-by-step 7-level workflow for designing believable fantasy and fictional world maps (scale, climate zones, landmasses, mountains, rivers, biomes, points of interest). Use when starting a map from scratch, planning map layers, fixing map inconsistencies, or deciding travel scale and world scope.
allowed-tools: map_design_tools
---

# World Map 7 Levels

A causal, top-down workflow for building believable world, continent, or regional maps that hold up to scrutiny while minimizing structural backtracking.

## When to Use

- Starting a new fantasy, sci-fi, RPG, or novel map from a blank canvas
- Auditing an existing map for causal order-of-effects errors
- Locking down map scale, travel pacing, and scope before drawing terrain
- Deciding between an omniscient atlas view and an in-world cartographer's perspective

## Steps

### Level 1: Scale

Establish scale first so distances, travel times, and settlement density remain consistent.

- Choose one primary scale tier:
  - **World Map Scale**: Continents, oceans, major empires, long-distance voyages.
  - **Regional Scale**: Kingdoms, provinces, campaign play areas (standard hex range: 6 to 24 miles per hex).
  - **Battle Map Scale**: Tactical encounters (standard grid: 5 ft per square).
- Place a visual scale bar or grid immediately (e.g., 10 miles per square) and benchmark against a familiar real-world area (a country or state) to calibrate intuition.
- Avoid making the map too cramped (cities unrealistically a few miles apart) or too vast (empty dead space where empires span 10,000 miles without cultural divergence).

### Level 2: Climate Zones

Block out broad temperature bands BEFORE drawing land or biomes.

- Define whether the map covers a full globe, a northern hemisphere, or an equatorial belt.
- Paint rough latitude temperature zones (polar, temperate, subtropical, tropical) directly on a temporary guide layer so you do not forget them later.
- Overlay prevailing wind direction arrows (trades toward equator, westerlies in mid-latitudes) to prepare for rain shadows.
- Prevent "Minecraft maps" where Arctic tundra sits directly adjacent to hot deserts at the same latitude without an explicit magical explanation.

### Level 3: Landmasses

Shape the canvas with natural coastlines and strategic geography.

- Decide land-to-ocean ratio (supercontinent, scattered continents, archipelago, or narrow inland seas).
- Sketch rough tectonic plate boundaries (convergent, divergent, transform) so continents resemble imperfect puzzle pieces of an older supercontinent.
- Draw jagged, irregular, fractal-like coastlines with bays, peninsulas, and inlets; avoid smooth, rounded "blob" shapes.
- Decide who made the map in-world: omniscient accuracy vs. incomplete/distorted regional knowledge.
- Design gameplay and story geography intentionally: narrow land bridges (chokepoints), wide plains (large-scale movement/conflict), narrow seas (trade hubs).

### Level 4: Mountains

Add elevation before water because mountains dictate runoff and moisture.

- Place continuous mountain ranges along tectonic ridgelines rather than random scattered dots.
- Transition elevation gradually using foothills (flat plains -> low hills -> high hills -> peaks).
- Layer and overlap mountain symbols densely so ranges act as true geographic barriers.

### Level 5: Rivers and Lakes

Trace water strictly downhill from highlands to basins or oceans.

- Start streams in mountains/highlands and merge them into larger rivers (converging pattern, never splitting).
- Place more and larger rivers on the windward (wet) side of ranges and fewer/smaller rivers on the leeward (dry) side.
- Place lakes in terrain depressions or basins with at most one outflow river.

### Level 6: Biomes

Translate climate zones + wind + mountains + rivers into living terrain.

- Apply rain shadow logic: lush forests/jungles/wetlands on the windward side; plains, scrublands, or deserts on the leeward side.
- Use smooth gradients and transition zones (e.g., dense forest -> light woodland -> savanna -> scrubland -> desert) instead of hard borders.
- Commit intentionally to fantastical biomes (mushroom forests, cursed wastelands, ashen plains) when serving the story.

### Level 7: Points of Interest

Turn geography into a lived-in setting by asking "Why is this here?" for every marker.

- Place cities on rivers, trade crossroads, sheltered ports, strategic chokepoints, or resource hubs.
- Surround major cities with support networks: farmland, satellite villages, towns, and connecting roads.
- Maintain cultural naming consistency across regions, rivers, and ranges.
- Match detail density to purpose: lean and iconic for novels, richer for tabletop RPG campaigns, never cluttered.

## Gotchas

- Never skip Level 1 (Scale) and Level 2 (Climate Zones); fixing them after drawing biomes causes cascading rewrites.
- Always run `scripts/scale_and_travel_calculator.py` to sanity-check travel times between major settlements.
- Remember Rule 11: you may break any realism rule with magic or divine intervention, provided it is deliberate rather than accidental.
