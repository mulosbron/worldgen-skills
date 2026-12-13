# Procedural World Generation Skills

A collection of agent skills that turn your AI coding assistant into a **procedural world generator architect**: it designs and implements complete world generation systems for 2D, 2.5D (isometric), and 3D games — terrain, biomes, caves, object scatter, towns/dungeons, autotiling, and map/presentation systems. Works natively with Antigravity, Claude Code, Codex, Opencode, Cursor, Windsurf, and any other assistant that supports `AGENTS.md` and agent skills.

Techniques are abstracted from real production systems (voxel sandbox games, isometric open-world sandboxes, Godot/Unity systems, and classic roguelike heritage) into engine-agnostic guidance with concrete Godot 4 / GDScript implementations plus portable pseudocode for any engine.

## Install

Copy this folder into your project (or keep it in your global `~/.agents/` directory) so coding agents discover `AGENTS.md`:

```bash
cp -r worldgen-skills/ my-project/.agents/
```

Agents that read `AGENTS.md` pick up the skill table and load individual skills on demand.

## How It Works

`AGENTS.md` orchestrates the entire world-building workflow automatically in three steps:

1. **World Analysis & Specification** — `skills/worldgen-analysis/SKILL.md` locks the design: dimension (2D / 2.5D / 3D), engine, view (tiles vs. mesh), world model (fixed map vs. infinite chunked), seed & persistence strategy, and gameplay feature list. It writes its findings to `worldgen/architecture.md`.
2. **System Design & Implementation (parallel)** — `skills/worldgen-noise/SKILL.md` runs first, then up to 7 remaining system skills run in parallel as subagents. Each skill writes its algorithms, starting parameters, code, and pitfalls to `worldgen/*-results.md`. Steps whose output file already exists or are marked `N/A` are skipped automatically.
3. **Master Implementation Plan** — `skills/worldgen-report/SKILL.md` consolidates everything into `worldgen/final-report.md`: the full generation pipeline in execution order, code per system, a parameter cheat sheet, and a phased build plan.

## Skills

| Skill | System |
|---|---|
| `skills/worldgen-analysis/` | World spec recon: dimension, engine, seed strategy, feature list, applicability matrix |
| `skills/worldgen-noise/` | PRNG/seeds, Perlin/Simplex/FastNoiseLite, octaves, fBm, value remapping, shaping math |
| `skills/fastnoiselite/` | Cross-language FastNoise Lite reference (C#, C++, C99, GLSL/HLSL, Rust, JS/TS), enums, defaults, cellular & domain warp |
| `skills/fastnoise2/` | C++17 SIMD node-graph noise (`FastNoise2` v1.1.1), FastSIMD dispatch, serialized Node Editor trees, C#/Unreal/Rust/Java bindings |
| `skills/worldgen-terrain/` | Heightmaps, 3D density scanning, overhang deformation, chunking, terrain shaping tricks |
| `skills/worldgen-biomes/` | Threshold cascades, Whittaker matrix, atlas lookup, infinite Voronoi, multinoise climate space |
| `skills/worldgen-caves/` | Noise-band carving, 3D cave intersections, worms, rivers, depth-based ore difficulty |
| `skills/worldgen-scatter/` | Weighted tiles, object/vegetation rules, population phase ordering, context mobs |
| `skills/worldgen-sites/` | Jittered grid sampling, Wave Function Collapse, room stitching, structure rings |
| `skills/worldgen-autotiling/` | Wang/Blob terrain sets, bitmasks, layered tilemaps, batched terrain connects |
| `skills/wfc-map-generation/` | Wave Function Collapse maps (two-pass village layout + detail rules, ruleset validator, `tools/wfc_cli.py`) |
| `skills/plate-tectonics-worlds/` | Tectonically grounded planets and continents: plates and boundary landforms, triple junction validator, fractal coasts, wind belts and gyres, mountain settlements, procedural planet generator (5 sub-skills, Python CLIs). |
| `skills/planetary-climate/` | Planetary climate: rivers, seasonal ocean currents, prevailing winds, Koppen zones, biomes and ecology, map audit (6 sub-skills, `tools/world_climate_cli.py`). |
| `skills/map-design-relief/` | Hand-made world/regional maps: 7-level workflow, hydrology and relief rules, realism validator, travel scale, port scoring, diegetic cartography, Krita atlas (6 sub-skills, Python CLIs). |
| `skills/worldgen-presentation/` | World map, reveal/fog systems, water, depth-perception fixes, generation blending |
| `skills/worldgen-report/` | Consolidated pipeline, parameter cheat sheet, phased build plan |
| `skills/pcg-algorithms/` | Engine-agnostic PCG reference (random walker, MST dungeons, CA caverns, shader biomes/rivers, concentric infinite sectors, composable modifiers) |

## Usage

Open your project in your AI coding assistant and ask:

> Build a procedural world generation system for my game

or

> Generate a world: 2D top-down Godot 4, infinite, with biomes, caves and towns

`AGENTS.md` drives the full workflow automatically and skips any steps whose output files already exist, so you can safely re-run after adjusting decisions.

## Output

All output is written to a `worldgen/` folder in your project root:

| File | Description |
|---|---|
| `worldgen/architecture.md` | Locked world spec: dimension, engine, seed/persistence, feature list, applicability matrix |
| `worldgen/*-results.md` | Per-system design: chosen algorithms, parameters, code, pitfalls |
| `worldgen/final-report.md` | Master implementation plan ranked by pipeline order, with cheat sheet and phased roadmap |

## Layout

```text
worldgen-skills/
├── AGENTS.md
├── README.md
├── plugin.json
└── skills/
    ├── worldgen-analysis/SKILL.md
    ├── worldgen-noise/SKILL.md
    ├── fastnoiselite/SKILL.md
    ├── fastnoise2/SKILL.md
    ├── worldgen-terrain/SKILL.md
    ├── worldgen-biomes/SKILL.md
    ├── worldgen-caves/SKILL.md
    ├── worldgen-scatter/SKILL.md
    ├── worldgen-sites/SKILL.md
    ├── worldgen-autotiling/SKILL.md
    ├── worldgen-presentation/SKILL.md
    ├── worldgen-report/SKILL.md
    ├── pcg-algorithms/SKILL.md
    ├── wfc-map-generation/SKILL.md
    ├── plate-tectonics-worlds/SKILL.md
    ├── planetary-climate/SKILL.md
    └── map-design-relief/SKILL.md
```


## Local projects and references

See [vendored projects](VENDORED.md) for upstream sources, revisions, and import details.

- [godot-4-procedural-generation](libraries/com.github.gdquest-demos.godot-4-procedural-generation/) — Godot procedural generation algorithms and demos
- [OpenPixel-RPG](libraries/com.github.tensor2023.openpixel-rpg/) — Geographic inputs for procedural pixel-art RPG worlds
- [threejs-procedural-dungeon](libraries/com.github.majidmanzarpour.threejs-procedural-dungeon/) — Seeded Three.js dungeon generation and visualization
- [TileMapDual](libraries/com.github.pablogila.tilemapdual/) — Godot dual-grid autotiling with square and hex grids

## Local files

Use `.env.example` or a skill's documented configuration as a template. Local credentials, generated output, and downloaded assets belong in ignored paths. Read the relevant skill or upstream reference for setup and download instructions.
