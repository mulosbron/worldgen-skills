# Plate Tectonics Worlds Skillset

Skills, tools, and scripts for scientifically grounded cartography (3D globe projection, plate boundaries, hotspots), hand-drawn and tabletop RPG continent design, wind belts and ocean gyres, mountain settlements that avoid environmental determinism, and procedural planet simulation.

| Folder | Content |
| :--- | :--- |
| `plate-tectonics-architect/` | Plates, 7 boundary subtypes, 3D globe, hotspots |
| `continent-coastline-cartographer/` | Fractal coasts, fjords, continent layout, inking order |
| `climate-winds-currents-engine/` | 30° wind belts, ocean gyres, rain shadow |
| `mountain-civilizations-designer/` | Mountain borders, 3 settlement archetypes, anti-determinism |
| `procedural-planet-simulator/` | Voronoi plates, multi-octave noise, stress, biomes |
| `scripts/` | 7 Python CLIs |
| `tools/` | `tool_definitions.json` (7 JSON Schema tools), `mcp_server_stub.py` dispatcher |
| `assets/` | Templates and verified example outputs |

## CLI Quick Start

Requires Python 3.10+. `numpy` and `matplotlib` are only needed by the scripts that render images; everything else uses the standard library.

```bash
# 1. Classify a plate boundary
python3 scripts/plate_boundary_classifier.py --crust-a oceanic --crust-b continental --motion convergent

# 2. Validate triple junctions (no X-crossings)
python3 scripts/triple_junction_validator.py --input assets/templates/sample_plates_graph.json

# 3. Draft tabletop/RPG tectonics with D12 clock directions
python3 scripts/d12_tectonic_roller.py --plates 12 --water-ratio 0.70 --seed 42

# 4. Calculate wind belts and ocean gyres
python3 scripts/wind_and_gyre_calculator.py --rotation prograde --spin-multiplier 1.0

# 5. Generate an anti-deterministic mountain settlement
python3 scripts/mountain_settlement_generator.py --archetype trade --rain-shadow windward --seed 7

# 6. Generate a 2:1 equirectangular 12x6 (30°) map grid
python3 scripts/map_grid_overlay.py --width 2400 --height 1200 --output my_grid.png

# 7. Generate a procedural planet map (plates + elevation + biomes + winds)
python3 scripts/procedural_planet_gen.py --width 720 --height 360 --major-plates 8 --minor-plates 10 --seed 42 --output my_planet.png

# 8. List or call tools through the unified dispatcher
python3 tools/mcp_server_stub.py --list
```

## Sources

- https://www.youtube.com/watch?v=x_Tn66PvTn4 (plate tectonics, 3D globe mapping, GPlates/G.Projector, hotspots)
- https://www.youtube.com/watch?v=1Sp8cunh74E (fractal coastlines, fjords, reverse tectonics, mountain drawing technique)
- https://www.youtube.com/watch?v=cSFIEYmOAp0 (mountain cities, 3 settlement archetypes, mountain civilizations, anti-environmental-determinism)
- https://www.youtube.com/watch?v=X3abr8yAuxk (lithosphere/asthenosphere, wind belts, Coriolis, ocean gyres)
- https://www.youtube.com/watch?v=FSnwFubAUqs (magic vs weirdness matrix, Quadrosphere, D12/analog methods, ancient tectonics)
- https://www.youtube.com/watch?v=r6njLk-me-A (continent planning, rain shadow, pencil and inking order)
- https://www.youtube.com/watch?v=CeJz8tsgCPw (procedural Earth-like planet generator: Voronoi, Perlin octaves, stress, climate/biomes)
