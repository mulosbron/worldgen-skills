# Engine Porting Guide

The WFC solver operates purely on integer bitmasks, float weight arrays, and flat 1D grid indices, so it ports cleanly across engines.

## Godot 4.x (GDScript)

- **Files:** `scripts/godot/wfc.gd`, `scripts/godot/village.gd`, `scripts/godot/test_village.gd`.
- **Bitmask type:** `PackedInt64Array` (holds up to 62 modules cleanly without sign-bit issues).
- **Drawing ground:** Use a dual-grid `TileMapLayer` driven by `Village.ground(lay)` (each tile samples its 4 surrounding grass/dirt corners), or paint lanes via `TileMapLayer.set_cells_terrain_connect`.
- **Drawing props & buildings:** Spawn sprites for houses, trees, and Pass 2 details with Y-sorting enabled and pivot/offset anchored at each sprite's bottom edge.
- **GDScript gotchas:**
  - Indexing a `PackedFloat64Array` inside an `Array` returns a copy; write it back after modifying (`wfc.weights[c] = ws`).
  - Use `preload("res://wfc.gd")` in headless CLI tests because `class_name` requires an editor import pass.

## Unity (C#)

- **File:** `scripts/unity/WfcSolver.cs`.
- **Bitmask type:** `ulong[]` (holds up to 64 modules).
- **Drawing ground:** Paint dirt/grass cells using `Tilemap.SetTile` with a `RuleTile` (2D Tilemap Extras) to auto-connect road borders, or map the dual-grid corner mask to 16 autotiles.
- **Drawing props & buildings:** Instantiate prefabs for houses, trees, and Pass 2 details using Unity's Transparency Sort Mode set to Custom Axis `(0, 1, 0)` with sprite pivots at the bottom center.

## Other Engines (Python, TypeScript, Rust, C++)

- Keep the Park-Miller LCG (`_state = (_state * 48271) % 2147483647`) if you want cross-engine seed parity with the reference Python CLI and Godot scripts.
- For maps larger than a few thousand cells, replace the linear scan in `pick_cell()` with a binary min-heap keyed on `(entropy + noise)` over frontier cells.
