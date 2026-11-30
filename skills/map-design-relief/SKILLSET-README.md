# Map Design Rules and Physical Relief Skillset

Agent skills, tool schemas, runnable Python scripts, reference data, templates, and Krita/visual assets for fantasy and realistic world cartography and physical relief atlas production.

| Folder | Content |
| :--- | :--- |
| Six sub-skill folders | `SKILL.md` workflows |
| `scripts/` | 6 Python CLIs (the palette and relief scripts need `numpy` / `matplotlib`) |
| `tools/` | `map_design_tools.json` tool schemas |
| `references/` | 16-biome catalog, hypsometric palettes, tectonics matrix, cartography archetypes |
| `templates/` | Sample world spec, map brief, Krita layer checklist |
| `assets/` | Krita `.gpl` palette, palette card, sample relief map |

## CLI Quick Start

```bash
# 1. Audit the sample world map against the realism rules
python3 scripts/map_realism_validator.py templates/sample_world_spec.json

# 2. Map scale and travel time (40x30 squares, 10 miles per square, 180 mile route)
python3 scripts/scale_and_travel_calculator.py --width 40 --height 30 --miles-per-unit 10 --distance 180

# 3. Predict a biome from latitude, elevation, and rain shadow
python3 scripts/biome_and_rainshadow_engine.py --latitude 38 --elevation 1400 --coast-distance 250 --mountain-side leeward

# 4. Score a port or settlement site
python3 scripts/settlement_and_port_scorer.py --name "Bayhaven" --port --fresh-water --sheltered-bay --deep-water --ice-free --trade-route

# 5. Generate the Krita .gpl palette and reference card
python3 scripts/krita_atlas_palette_generator.py --output-dir assets

# 6. Generate a sample physical relief and watershed map PNG
python3 scripts/relief_elevation_visualizer.py --output assets/sample_physical_relief_map.png --seed 42
```

## Sources

1. WASD20 - *11 Rules for Making More Believable Fantasy Maps* (`https://www.youtube.com/watch?v=17NU-io9dmA`)
2. The Dark Lads - *The Seven Levels of Map-Making* (`https://www.youtube.com/watch?v=On4nxPBBjNs`)
3. DC Ferguson - *6 Tips for Geography and Map Making* (`https://www.youtube.com/watch?v=odhmCfsDHmA`)
4. Realistic World Map Case Study - *Tectonics, Topography, Heat Map & 16 Biomes* (`https://www.youtube.com/watch?v=AkMeBpTw1Rc`)
5. Cartography & Diegetic Fantasy Maps (`https://www.youtube.com/watch?v=TtgpJL080VE`)
6. Krita Physical Relief Atlas Tutorial (`https://www.youtube.com/watch?v=NkNA6OnhK50`)
