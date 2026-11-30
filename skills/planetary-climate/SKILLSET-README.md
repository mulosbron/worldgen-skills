# Worldbuilding Climate, Rivers, Ocean Currents, Winds & Biomes Skillset

A complete, modular **Agent Skillset + Deterministic CLI Tools + Visual Diagram Generator + Validation Suite** synthesized from physical geography and fantasy worldbuilding methodologies.

## Package Structure

```text
planetary-climate/
├── SKILL.md
├── SKILLSET-README.md
├── worldbuilding-climate-pipeline/          # Master 7-stage orchestrator skill
├── worldbuilding-tectonics-and-rivers/      # Plate tectonics, rivers, coasts, islands, glaciers
├── worldbuilding-ocean-currents/            # Seasonal gyres, shelf rules, sea ice, ENSO, Blender setup
├── worldbuilding-prevailing-winds/          # Anticyclones, ITCZ shifts, Coriolis flips, mountain deflection
├── worldbuilding-koppen-climates/           # Koppen Hadley/Ferrel/Polar placement & rain shadows
├── worldbuilding-biomes-and-ecology/        # Story-driven biomes, biomass pyramids & material culture
├── tools/
│   ├── world_climate_cli.py                     # Zero-dependency Python 3 deterministic rule engine CLI
│   └── mcp_tool_definitions.json                # JSON Schema tool declarations (MCP / Agent compatible)
├── scripts/
│   ├── render_planetary_diagram.py              # Matplotlib planetary wind/gyre/climate diagram generator
│   └── validate_skillset.py                     # Automated skill frontmatter & CLI test suite
└── examples/
    ├── sample_planet.json                       # Complete sample world for map auditing
    ├── sample_river_network.json                # Sample river graph with downhill check & magic override
    └── planetary_circulation_earthlike.png      # Pre-rendered sample planetary circulation diagram
```

## Quick Start

Run any tool directly with Python 3 (core CLI uses Python standard library only):

```bash
# 1. Ocean currents, sea ice & ENSO rules
python3 tools/world_climate_cli.py currents --spin prograde --cells 3 --season summer

# 2. Prevailing winds, pressure centers & mountain deflection angle
python3 tools/world_climate_cli.py winds --spin prograde --season summer --wind-bearing 240 --mountain-axis 160

# 3. Predict Koppen climate & biome for any region
python3 tools/world_climate_cli.py koppen --lat 22 --elevation 150 --current cold --wind offshore --rain-shadow

# 4. Validate a river network graph (downhill flow + settlement hotspots)
python3 tools/world_climate_cli.py river-trace --input examples/sample_river_network.json

# 5. Audit a full world map against the 9 Geography Facts
python3 tools/world_climate_cli.py validate-map --input examples/sample_planet.json

# 6. Scaffold a story-driven Biome & Culture Dossier
python3 tools/world_climate_cli.py biome-scaffold --name "Arm of the Gods Rain Shadow" --koppen BWh

# 7. Render a planetary circulation & gyre diagram (requires matplotlib)
python3 scripts/render_planetary_diagram.py --spin retrograde --cells 5 --output my_planet.png

# 8. Run the automated skillset validation suite
python3 scripts/validate_skillset.py
```

## Using the Skills with AI Agents

Each sub-skill folder follows the standard `SKILL.md` specification (YAML frontmatter `name` + `description`, concise imperative workflow, bundled `references/` and `assets/`). You can copy individual skill folders directly into your agent's `skills/` directory or register `tools/mcp_tool_definitions.json` in your tool-calling / MCP runtime.
