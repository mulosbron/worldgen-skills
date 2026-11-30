---
name: plate-tectonics-worlds
description: Designs tectonically grounded planets and continents with plates and boundary landforms, triple junction validation, fractal coastlines, wind belts and ocean gyres, mountain settlements, and procedural planet generation. Use for plate tectonics, continent layout, hotspots, retrofitting geology onto a map, or generating an equirectangular planet map in Python.
---

# Plate Tectonics Worlds

Router for five focused sub-skills plus Python CLIs (Python 3.10+). Read the matching sub-skill before running its tool; `scripts/`, `tools/`, and `assets/` paths are relative to this folder.

| Sub-skill | Use it for | CLI |
|---|---|---|
| [`plate-tectonics-architect`](plate-tectonics-architect/SKILL.md) | Plates, crust, boundary landforms, hotspots, reverse tectonics | `scripts/plate_boundary_classifier.py`, `scripts/triple_junction_validator.py`, `scripts/d12_tectonic_roller.py` |
| [`continent-coastline-cartographer`](continent-coastline-cartographer/SKILL.md) | Fractal coasts, feature order, mountain drawing, inking | `scripts/map_grid_overlay.py` |
| [`climate-winds-currents-engine`](climate-winds-currents-engine/SKILL.md) | 30° wind belts, gyres, retrograde/fast/slow spin, rain shadow | `scripts/wind_and_gyre_calculator.py` |
| [`mountain-civilizations-designer`](mountain-civilizations-designer/SKILL.md) | Resource/trade/religious mountain settlements, anti-determinism | `scripts/mountain_settlement_generator.py` |
| [`procedural-planet-simulator`](procedural-planet-simulator/SKILL.md) | Voronoi plates, fBm continents, stress mountains, biomes in code | `scripts/procedural_planet_gen.py` |

## Workflow

1. Set planet parameters and plates; validate the plate graph with `scripts/triple_junction_validator.py`.
2. Classify boundaries into landforms, then shape coasts and continents.
3. Apply winds, currents, and rain shadow; place settlements last.
4. For a generated planet, start from `procedural-planet-simulator` and tune its parameters.

`scripts/map_grid_overlay.py` and `scripts/procedural_planet_gen.py` need `numpy`/`matplotlib`. Tool dispatcher: `tools/mcp_server_stub.py`. Overview: [`SKILLSET-README.md`](SKILLSET-README.md).

## Handoffs

- Seasonal winds, currents, and Koppen zones in depth: [`../planetary-climate/SKILL.md`](../planetary-climate/SKILL.md)
- Map layout audit and physical relief painting: [`../map-design-relief/SKILL.md`](../map-design-relief/SKILL.md)
- In-game terrain and biome code: [`../worldgen-terrain/SKILL.md`](../worldgen-terrain/SKILL.md), [`../worldgen-biomes/SKILL.md`](../worldgen-biomes/SKILL.md)
