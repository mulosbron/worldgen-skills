---
name: worldbuilding-climate-pipeline
description: Orchestrate the complete end-to-end worldbuilding pipeline from plate tectonics and rivers through ocean currents, sea ice, prevailing winds, Koppen climate zones, and story-driven biomes. Use when building a realistic fantasy planet or continent from scratch or auditing an entire world's physical and ecological coherence.
---
# Worldbuilding Climate Pipeline (Master Orchestrator)

Coordinate all five specialist worldbuilding skills in physical causal order so every river, desert, storm front, port city, and culture follows logically from the layers beneath it.

## When to Use

- Creating a new fantasy planet, moon, or continent from scratch
- Running a full-stack realism audit on an existing fantasy world map
- Coordinating multi-layer handoffs between tectonics, hydrology, oceanography, meteorology, climatology, and ecology

## Master 7-Stage Pipeline

Execute each stage in order, passing outputs downstream:

1. **Stage 1 - Planetary Parameters:** Lock in spin (`prograde`/`retrograde`), circulation cells per hemisphere (`1`/`3`/`5`/`7`), axial tilt, moons (tides), and special cases (`water_world`, `tidally_locked`).
2. **Stage 2 - Tectonics, Terrain & Rivers (`worldbuilding-tectonics-and-rivers`):** Sketch plate boundaries -> place mountain ranges, rift valleys, volcanic/coral islands, fjords/bays/peninsulas, and glacial features -> trace downhill river networks and floodplains.
3. **Stage 3 - Ocean Currents, Sea Ice & ENSO (`worldbuilding-ocean-currents`):** Mark seasonal ITCZ -> draw closed interlocking NH Summer and NH Winter gyres deflecting at continental shelves -> layer seasonal sea ice (-2 C) -> place ENSO dipoles, fishing hotspots, coral reefs, and shipping lanes.
4. **Stage 4 - Prevailing Winds & Fronts (`worldbuilding-prevailing-winds`):** Place oceanic subtropical highs (35 deg summer / 25 deg winter, biased to cold currents), winter continental highs, and polar highs -> spiral anticyclones with cross-equatorial Coriolis flips -> apply mountain lift vs. deflection -> draw low-pressure convergence fronts.
5. **Stage 5 - Koppen Climate Zones (`worldbuilding-koppen-climates`):** Mask terrain >800 m -> score moisture/temperature -> place Hadley cell zones (`Af`, `Am`, `Aw`, `BWh`, `BSh`) -> extend poleward (`C/D` temperate, `Dfc` taiga, `ET` tundra, `EF` ice cap) -> layer mountain rain shadows and altitudinal micro-biomes.
6. **Stage 6 - Story-Driven Biomes & Culture (`worldbuilding-biomes-and-ecology`):** Flesh out landscape/water struggles, seasonal variance, 4-tier biomass pyramids, sensory details, architecture, clothing, and trade goods.
7. **Stage 7 - Automated Verification & Visual Reference:** Run the CLI validators and render a planetary circulation diagram:

```bash
python3 tools/world_climate_cli.py validate-map --input examples/sample_planet.json
python3 tools/world_climate_cli.py river-trace --input examples/sample_river_network.json
python3 scripts/render_planetary_diagram.py --spin prograde --cells 3 --output planetary_circulation.png
```

## Intentional Magic Rule-Breaking Protocol

Know the rules so you can break them **on purpose**:
- Whenever magic, gods, or sci-fi tech overrides a physical rule (uphill river, frozen equator, desert inside a jungle, raised tectonic cliff), tag it with `magical_override: true` and write down the **secondary consequences** (aftershocks, displaced trade, unique adaptations) so the world stays immersive.
