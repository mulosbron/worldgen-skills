---
name: wfc-ruleset-designer
description: Design, balance, and validate custom Wave Function Collapse (WFC) module sets, socket tables, and weights for non-village 2D maps such as dungeons, height-ladder terrain, room interiors, level chunks, and set-piece worlds. Use when the user wants a custom WFC biome, dungeon, interior, or new tile ruleset.
---

> **Nested sub-skill of [`wfc-map-generation`](../SKILL.md).** Paths such as `tools/`, `scripts/`, `presets/`, `configs/`, `prompts/`, `templates/` or `tests/` that do not exist inside this folder resolve from the parent skill root (`../`).
# WFC Ruleset Designer

Design custom WFC module definitions, socket compatibility pairs, and weight distributions that solve reliably without contradictions or dead rules.

## When to Use

- The user's game is not a pixel-art village (e.g., dungeon crawler, island terrain, sci-fi station, room interiors, platformer chunks).
- The user wants to add new modules, props, or biomes to an existing WFC solver.
- A custom ruleset is hitting frequent contradictions or unbalanced tile distributions.

## Workflow

### 1. Choose a Proven Socket Pattern

Match the user's domain to one of these core patterns (see `skills/wfc-map-generator/references/pitfalls-and-patterns.md`):

- **Connected networks (roads, corridors, pipes):** Socket `R` on connected sides, `s` on closed sides, `G` on open ground, `D` on doors/entrances. Pair `R-R`, `s-G`, `s-s`, `G-G`, `s-D`, `D-R`. Omit dead-end pieces if every path must continue.
- **Dungeons (rooms + corridors):** Wall socket `W`, open floor `O`, doorway `D`. Allow `D` to fit only a corridor's `O` so every room entrance connects to a walkable hallway.
- **Height-ladder terrain (water, sand, grass, forest):** Assign integer heights to corners where adjacent corners differ by at most 1. Encode each side's socket as its two corner heights (e.g., `"12"`) and let each socket fit only itself. This topology rarely hits contradictions.
- **Room interiors (second pass):** Constrain beds and shelves to wall-adjacent spots, rugs to interior floor spots, and keep spots directly in front of doors empty.
- **Hand-crafted level chunks:** Treat whole designed rooms as single WFC modules with their exits as N/E/S/W sockets.
- **Fixed set pieces:** Pre-collapse anchor structures (castle, player spawn) using `collapse(cell, module)` before `run()`, verifying `(domain[cell] & (1 << module)) != 0` first.

### 2. Balance Family Weights

- Keep total modules at or below 62 (for signed 64-bit bitmasks) or 64 (`ulong`).
- Always include at least one low-constraint "plain ground" or "empty" module that fits most neighbors to absorb tension and prevent contradictions.
- Scale down large module families: if a category has `N` rotational/topological variants (such as 11 road pieces), divide each variant's weight so the family total matches the desired map coverage.

### 3. Export and Validate as JSON

Write the ruleset as JSON matching the schema in `skills/wfc-map-generator/assets/village_layout_rules.json` and run the validator tool:

```bash
python3 tools/validate_ruleset.py path/to/custom_rules.json --width 8 --height 6 --seeds 200
```

Inspect the output for:

- Zero schema errors and no orphan sockets.
- Acceptable contradiction rate (ideally 0% or <5% with seed-retry loop).
- Zero "never placed" modules in the placement histogram.

## Gotchas

- **Tight loops without escape valves:** Removing plain-ground fallback tiles causes contradiction spikes on larger grids.
- **Multi-tile chained props (like fences):** Ensure Pass 1 geometry leaves enough contiguous valid spots for the minimum chain length (e.g., 4 spots), or the chained prop will silently never appear.
- **Unchecked forced collapses:** `collapse(cell, forced)` skips domain checks; always test `domain[cell] & (1 << forced)` before forcing a set piece.
