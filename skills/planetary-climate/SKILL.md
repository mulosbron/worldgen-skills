---
name: planetary-climate
description: Builds physically coherent planetary climate for fictional worlds, from tectonics and rivers through seasonal ocean currents, prevailing winds, Koppen zones, and story-driven biomes, with a deterministic rule-engine CLI. Use for Earth-like or exotic planets (retrograde, multi-cell, water-world, tidally locked), river network validation, map realism audits, or biome dossiers.
---

# Planetary Climate

Router for six focused sub-skills plus a zero-dependency Python CLI. Read the matching sub-skill before running its tool; CLI paths are relative to this folder.

| Sub-skill | Use it for | CLI |
|---|---|---|
| [`worldbuilding-climate-pipeline`](worldbuilding-climate-pipeline/SKILL.md) | Full 7-stage pipeline or whole-world audit | all |
| [`worldbuilding-tectonics-and-rivers`](worldbuilding-tectonics-and-rivers/SKILL.md) | Rivers, coasts, islands, glaciers | `tools/world_climate_cli.py river-trace` / `validate-map` |
| [`worldbuilding-ocean-currents`](worldbuilding-ocean-currents/SKILL.md) | Seasonal gyres, sea ice, ENSO | `tools/world_climate_cli.py currents` |
| [`worldbuilding-prevailing-winds`](worldbuilding-prevailing-winds/SKILL.md) | Pressure centers, ITCZ, fronts, mountain deflection | `tools/world_climate_cli.py winds` |
| [`worldbuilding-koppen-climates`](worldbuilding-koppen-climates/SKILL.md) | Koppen placement and rain shadow | `tools/world_climate_cli.py koppen` |
| [`worldbuilding-biomes-and-ecology`](worldbuilding-biomes-and-ecology/SKILL.md) | Biomes, food webs, material culture | `tools/world_climate_cli.py biome-scaffold` |

Circulation diagram (needs `matplotlib`): `scripts/render_planetary_diagram.py`. Self-check: `python scripts/validate_skillset.py`. Overview: [`SKILLSET-README.md`](SKILLSET-README.md).

## Handoffs

- Plates, hotspots, and generated planets: [`../plate-tectonics-worlds/SKILL.md`](../plate-tectonics-worlds/SKILL.md)
- Map scale, relief, and cartography: [`../map-design-relief/SKILL.md`](../map-design-relief/SKILL.md)
- In-game biome code: [`../worldgen-biomes/SKILL.md`](../worldgen-biomes/SKILL.md)
