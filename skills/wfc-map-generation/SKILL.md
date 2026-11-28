---
name: wfc-map-generation
description: Add deterministic two-pass Wave Function Collapse (WFC) procedural map generation to any 2D tile-based game (Godot, Unity, or custom engines). Use when the user asks to generate tile maps, pixel-art villages, connected roads, rule-based layouts, detail passes, or integrate WFC into an existing tilemap/sprite system.
---
# WFC Map Generator

Build a two-pass Wave Function Collapse (WFC) map generator that fits directly into an existing 2D game project: Pass 1 generates a coherent coarse layout (connected roads, houses facing roads, trees, grass) and Pass 2 runs on a 4x4 finer grid for context-aware details (fences, flowers, bushes, mushrooms, pebbles, tufts).

## When to Use

- The user wants procedural 2D maps where tiles follow adjacency rules (roads join up, doors face roads, no broken edges).
- The user asks to add WFC map generation to a Godot, Unity, or custom 2D game project.
- The user wants a coarse-to-fine two-pass generator with deterministic seeds.

## Workflow

### 1. Inspect the Existing Project First

Before writing any code, inspect the codebase to determine:

- Engine and language (e.g., Godot 4 GDScript, Unity C#, Python/Pygame, TypeScript).
- How maps are currently drawn (tilemap API such as Godot `TileMapLayer.set_cell` or Unity `Tilemap.SetTile`, tile size, sprite nodes, and Y-sorting by bottom edge).
- Available art assets (ground tiles, structures, props).

Integrate into the existing map system instead of creating a parallel map renderer. Preserve the project's tile size and art. If the game is not a village, ask the user which modules, sockets, and adjacency rules they want before implementing.

### 2. Implement the Core Bitmask WFC Solver

Use the reference implementation in `scripts/godot/wfc.gd`, `scripts/unity/WfcSolver.cs`, or `scripts/python/wfc.py` and consult `references/algorithm-spec.md`.

Key architectural requirements:

- Store each cell's candidate modules as a 64-bit bitmask (holds up to 62 modules in GDScript `int` or 64 in C# `ulong`).
- Precompute `_allowed[dir][module_a]` bitmasks once during setup from `(N, E, S, W)` sockets and symmetric `fit_pairs`.
- Compute Shannon entropy `log(W) - sum(w * log(w)) / W` plus per-step random tie-break noise (`0.05` in Pass 1, `0.3` in Pass 2).
- Use frontier growth: only unpicked cells adjacent (8-neighborhood) to an already collapsed cell compete; fall back to all open cells if the frontier is empty.
- Use a single deterministic seeded RNG (Park-Miller LCG: `_state = (_state * 48271) % 2147483647`) for all picks, restarting with `seed * 1000 + attempt` on contradiction.

### 3. Implement Pass 1 (Layout) and Pass 2 (Details)

Consult `references/village-ruleset.md` and `assets/village_layout_rules.json` / `assets/village_detail_rules.json` for exact weights and sockets.

- **Pass 1 (Layout, default 8x6 of 32 px cells):** 14 modules (11 road pieces with 2, 3, or 4 connections and no dead ends; house; tree; grass). Ban houses from the bottom row so doors never face the map edge. Force the first pick to be a house in one of the 4 middle cells.
- **Dual-Grid Ground:** Convert road connections and front paths (below houses that sit above roads) into a `(2*w+1) x (2*h+1)` grass/dirt corner grid so lanes are 2 spots (16 px) wide.
- **Pass 2 (Details, 4x4 spots of 8 px per cell = 32x24):** Populate per-spot allowed modules and weights from the Pass 1 layout and dual-grid ground. Block every non-pebble detail in the spot row directly above a house or tree (where roofs and crowns overhang). Enforce horizontal fence runs of length >= 4 using directional sockets `(a1-a2, b1-b2, c1-a2, c1-c2)` and vertical non-stacking (`f` never touches `f`). Start Pass 2 at the grass spot nearest the first house's front door.

### 4. Wire Rendering and Art Progression

Follow a cheapest-first art workflow:

1. Draw colored placeholder shapes first to verify topology and rules.
2. Map the project's existing tiles and Y-sorted sprites (sorted by bottom edge) to the WFC modules.
3. If SpriteCook MCP tools are available in the session, generate a matching dual-grid grass/dirt tileset and exact-size sprites.

Always tell the user the exact file and constants where module weights and adjacency rules can be tweaked.

### 5. Verify Before Finishing

Run automated checks across 200 layout seeds and at least 12 detail seeds (see `skills/wfc-map-validator/SKILL.md` and `scripts/python/test_village.py`):

- Zero contradictions across 200 layout seeds and exact determinism on repeat runs.
- Every house has a road directly below it and no house sits in the bottom row.
- Every road exit connects to a road exit, a house door, or the map edge.
- Every detail obeys terrain, proximity, overhang, and fence-run invariants.
- Include a debug view showing remaining options per cell shrinking after each pick.

## Gotchas

- **Family weight inflation:** Weights are per module. Eleven road modules at a house's weight will flood the map; scale multi-variant families down (e.g., `0.3 * base_weight`).
- **GDScript packed array copies:** Indexing a `PackedFloat64Array` inside an `Array` returns a copy. Always write modified per-cell weight arrays back (`wfc.weights[c] = ws`).
- **Godot headless tests:** Load scripts via `preload("res://...")` in CLI tests because `class_name` requires an editor import pass first.
- **Silent dead rules:** A rule can compile and pass without ever firing (for example, fence runs needing 4 contiguous grass spots). Always log per-module placement counts in tests.
- **Overhang collisions:** Tall sprites (houses, trees) overlap the spot row above their footprint; explicitly block ground foliage in that overhang row.

---

## Integrated Skillset (sub-skills, scripts & tools)


| Sub-skill | Use it for |
|---|---|
| [`wfc-map-validator`](wfc-map-validator/SKILL.md) | Test, benchmark, and visually debug Wave Function Collapse (WFC) map generators across hundreds of seeds. |
| [`wfc-ruleset-designer`](wfc-ruleset-designer/SKILL.md) | Design, balance, and validate custom Wave Function Collapse (WFC) module sets, socket tables, and weights for non-village 2D maps such as dungeons, height-ladder terrain, room interiors, level chunks, and set-piece… |

**Bundled resources:** `assets/` · `references/` · `scripts/` · `tools/`

Original skillset overview: [`SKILLSET-README.md`](SKILLSET-README.md). Read the matching sub-skill before running its tools; tool CLIs are relative to this skill folder.
