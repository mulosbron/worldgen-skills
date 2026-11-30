---
name: worldbuilding-tectonics-and-rivers
description: Design physically realistic fantasy maps covering plate tectonics, downhill river networks, coastlines, islands, altitude micro-biomes, and glacial terrain. Use when a user asks to place rivers, mountains, valleys, fjords, bays, peninsulas, islands, or glaciers on a fantasy world map, audit map realism, or intentionally break geological rules for magic.
---
# Worldbuilding Tectonics and Rivers

Build the physical foundation of a fantasy world map so geology, hydrology, coastlines, and settlements obey real-world physics everywhere except where you intentionally break the rules for magic or story.

## When to Use

- Sketching tectonic plates, mountain chains, rift valleys, earthquake zones, or volcanic chains
- Placing rivers, floodplains, deltas, and early riverine settlements or trade routes
- Designing vertical mountain micro-biomes and high-altitude isolated cultures
- Adding volcanic vs. coral islands, fjords, bays, peninsulas, or glacial legacy landforms
- Auditing an existing fantasy map for physics mistakes vs. intentional magical exceptions

## Steps

### 1. Sketch Plate Tectonics First

Treat the crust like a cracked eggshell moving on a conveyor belt. Draw a rough, internal-only tectonic plate sketch with movement arrows before drawing shorelines or mountains.

- **Convergent boundaries (pushing together):** Raise mountain ranges (Himalaya-style) and generate earthquakes.
- **Divergent boundaries (pulling apart):** Form rift valleys, mid-ocean ridges, magma upwelling, volcanoes, and new landmasses.
- **Transform boundaries (sliding past):** Create fault lines and seismic corridors.
- **Magical overrides:** If magic alters tectonics (e.g., raising a cliff with an artifact), carry forward the consequences such as decades of earthquakes and aftershocks.

### 2. Route Rivers Strictly Downhill

Water always follows topographic contours shaped by tectonics and erosion. Never draw rivers flowing uphill, crossing mountain ridges, or splitting randomly inland (natural rivers merge at confluences and only split in flat deltas or braided floodplains).

- Start headwaters in highlands, glacial melt, or wet windward mountain slopes.
- Map fertile sediment floodplains (like the Yellow River, Nile, or Tigris-Euphrates) where periodic flooding drives agriculture, irrigation, flood-control bureaucracy, and early cities.
- Treat rivers as pre-agricultural lifelines and downstream travel highways (rafting downstream is far easier than moving upstream).
- Validate river networks programmatically with:

```bash
python3 tools/world_climate_cli.py river-trace --input examples/sample_river_network.json
```

### 3. Layer Vertical Altitude Micro-Biomes

Temperature drops and oxygen thins with elevation, creating stacked ecosystems on a single mountain range:

- **Base:** Warm lowland or tropical forest (depending on latitude).
- **Mid-elevation:** Temperate deciduous and conifer forests.
- **Highland (>1,000 m):** Cool, defensible terrain fostering isolated cultures, cold-weather attire, and mountain architecture (comparable to Lesotho).
- **Alpine zone:** Scrubby alpine tundra.
- **Summits:** Bare rock, glaciers, and snow-capped peaks (natural barriers, ruins, or lairs).

### 4. Place Islands by Geological Origin

Assign every island or archipelago a physical (or explicitly magical) origin:

- **Volcanic islands:** Born from tectonic/underwater volcanism; dramatic peaks, lush jungles, active craters (Hawaii-style).
- **Coral islands:** Low-lying reefs and lagoons built over millennia in warm tropical currents; rich marine life.
- Use island isolation to breed endemic flora/fauna, distinct cultures, naval choke points, and maritime conflict.

### 5. Detail Coastlines and Glacial Legacy

- **Fjords:** Glacially carved steep inlets offering sheltered natural harbors and cliffside defenses.
- **Bays:** Safe storm shelters, trade ports, and hidden coves for raiders.
- **Peninsulas:** Strategic maritime choke points and seats of sea-controlling empires (Rome-style).
- **Glaciers:** Carve U-shaped valleys, lakes, fjords, and moraines (debris ridges). Retreating ice triggers **isostatic rebound** (land slowly rising from the sea, exposing new territory, minerals, fossils, or ancient ruins) and can form kilometer-high natural barriers.

### 6. Audit the Map

Run the automated 9-facts map auditor against your world JSON:

```bash
python3 tools/world_climate_cli.py validate-map --input examples/sample_planet.json
```

Read `references/geography-rules.md` for the full reference table of all 9 geographic facts and magical rule-breaking patterns.

## Gotchas

- Readers assume real-world physics by default; an accidental uphill river or unmotivated desert breaks immersion on page one.
- Always document intentional magical anomalies explicitly (`magical_override: true`) so you know which rules are broken by design and can build story consequences around them.
- Natural harbors almost always generate settlements; place port cities where bays, fjords, or river mouths actually exist.
