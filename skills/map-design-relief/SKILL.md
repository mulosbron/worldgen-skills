---
name: map-design-relief
description: Designs and audits believable world, regional, and physical relief maps with a 7-level workflow, hydrology and tectonic rules, rain-shadow biomes, port and settlement scoring, diegetic cartography, and a Krita physical atlas workflow. Use for hand-made maps, map realism audits, map scale and travel time, hypsometric palettes, or in-world map styles.
---

# Map Design and Physical Relief

Router for six focused sub-skills plus Python CLIs. Read the matching sub-skill before running its tool; `scripts/`, `references/`, `templates/`, and `assets/` paths are relative to this folder.

| Sub-skill | Use it for | CLI |
|---|---|---|
| [`world-map-7-levels`](world-map-7-levels/SKILL.md) | Map from a blank canvas: scale to points of interest | `scripts/scale_and_travel_calculator.py` |
| [`hydrology-and-watersheds`](hydrology-and-watersheds/SKILL.md) | Rivers, lakes, deltas, hydrology audit | `scripts/map_realism_validator.py` |
| [`tectonics-and-physical-relief`](tectonics-and-physical-relief/SKILL.md) | Mountain placement, relief types, coasts, islands | `scripts/relief_elevation_visualizer.py` |
| [`climate-rain-shadow-biomes`](climate-rain-shadow-biomes/SKILL.md) | Latitude bands, rain shadow, 16 biomes | `scripts/biome_and_rainshadow_engine.py` |
| [`settlements-and-diegetic-cartography`](settlements-and-diegetic-cartography/SKILL.md) | City and port sites, in-world map styles | `scripts/settlement_and_port_scorer.py` |
| [`krita-physical-atlas-workflow`](krita-physical-atlas-workflow/SKILL.md) | Krita/GIMP layers, palette, hillshading | `scripts/krita_atlas_palette_generator.py` |

## Workflow

1. Fill `templates/worldbuilding_map_brief.md` and lock the scale first.
2. Work the 7 levels in order, loading the specialist sub-skill at each level.
3. Describe the map as JSON (`templates/sample_world_spec.json`, which contains deliberate errors) and run `python scripts/map_realism_validator.py <spec>`.
4. Paint the relief with `krita-physical-atlas-workflow`.

The palette and relief image scripts need `numpy`/`matplotlib`. Overview: [`SKILLSET-README.md`](SKILLSET-README.md).

## Handoffs

- Plate networks and generated planets: [`../plate-tectonics-worlds/SKILL.md`](../plate-tectonics-worlds/SKILL.md)
- Seasonal climate and Koppen zones: [`../planetary-climate/SKILL.md`](../planetary-climate/SKILL.md)
- In-game world map and fog of war: [`../worldgen-presentation/SKILL.md`](../worldgen-presentation/SKILL.md)
