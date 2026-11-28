---
name: wfc-map-validator
description: Test, benchmark, and visually debug Wave Function Collapse (WFC) map generators across hundreds of seeds. Use when verifying determinism, checking contradiction rates, auditing module placement histograms, inspecting entropy propagation steps, or diagnosing silent rules that never fire.
---

> **Nested sub-skill of [`wfc-map-generation`](../SKILL.md).** Paths such as `tools/`, `scripts/`, `presets/`, `configs/`, `prompts/`, `templates/` or `tests/` that do not exist inside this folder resolve from the parent skill root (`../`).
# WFC Map Validator

Verify that a WFC map generator solves reliably, stays deterministic across seeds, obeys every spatial invariant, and actually places every configured module.

## When to Use

- After implementing or modifying a WFC solver, socket table, or weight table.
- When debugging contradictions, missing props, overlapping sprites, or broken road/door connections.
- Before shipping a procedural map generator in Godot, Unity, or Python.

## Workflow

### 1. Run the Automated Invariant Suite

Execute the Python test suite (or Godot headless test):

```bash
python3 scripts/python/test_village.py
```

For Godot 4.x projects:

```bash
godot --headless --script res://test_village.gd
```

Confirm all invariants pass:

- 200 layout seeds solve with 0 contradictions and produce identical maps on repeated runs.
- First pick is always a house in one of the 4 center cells.
- Every house has a road directly below it; no house sits on the bottom row.
- Every road exit connects to another road exit, a house door, or the map edge (never into a road's side).
- Every detail spot obeys ground type, proximity radius, overhang blocking, and fence-run structure (left end, middles, right end, length >= 4, no vertical stacking).

### 2. Audit Module Placement Histograms

Run the benchmark CLI to detect rules that silently never fire:

```bash
python3 tools/wfc_cli.py benchmark --seeds 200 --detail-seeds 25
```

If any module count is `0`, inspect whether layout geometry leaves no valid contiguous spots (e.g., front paths splitting grass strips below a fence's 4-spot minimum) or whether weights are drowned out by a larger module family.

### 3. Inspect Entropy Propagation and Visual Previews

Inspect remaining option counts shrinking step by step:

```bash
python3 tools/wfc_cli.py debug-steps --seed 1 --steps 5
```

Render a color-coded debug PNG and ASCII preview to catch visual issues (such as flowers on roofs or disconnected paths):

```bash
python3 tools/wfc_cli.py generate --seed 1 --png /tmp/village_seed1.png
```

## Gotchas

- **Testing too few seeds:** A ruleset that works on 3 seeds can still contradict on seed 47. Always batch-test at least 200 seeds.
- **Hidden RNG desync:** Never mix engine global random functions with the solver's seeded RNG; route every tie-break, start-cell pick, and weighted roll through the same seeded generator.
