# Pitfalls and Reusable WFC Patterns

## Common Pitfalls

1. **Family weight inflation:** Weights are per module, not per category. Eleven road variants given the same weight as one house will bury the map in roads. Scale large families down proportionally.
2. **Contradictions on tight sockets:** Always keep a low-constraint fallback module (e.g., plain grass or empty) and wrap Pass 1 in a seed-retry loop. Stress-test across at least 200 seeds before trusting a ruleset.
3. **Random cell order instead of lowest entropy:** Picking cells at random scatters incompatible islands and spikes contradictions. Lowest entropy + frontier growth keeps the map coherent.
4. **Details ignoring sprite overhang:** Tall sprites (houses, trees) extend above their footprint cell. Block foliage in the spot row directly above them so flowers never appear on roofs.
5. **Rules that silently never fire:** Multi-spot chained rules (like 4-spot fence runs) can be quietly starved by front paths cutting grass into 2-spot gaps. Always print module placement counts in automated tests.
6. **Slow string matching in the inner loop:** Precompute `_allowed[dir][module_a]` bitmasks once in `setup()` so propagation is pure bitwise OR/AND.

## Reusable WFC Patterns Beyond Villages

- **Dungeons:** Rooms, corridors, and doors as modules. Wall socket `W`, floor `O`, door `D`; allow `D` to fit only a corridor's `O`.
- **Height-ladder terrain:** Water, sand, grass, and forest on grid corners where neighbors differ by at most 1 step. Encode each side's socket as its two corner values (e.g., `"12"`) and let sockets match only themselves.
- **Room interiors (Pass 2):** Beds and shelves against walls, rugs in the center, and empty floor directly in front of doors.
- **Hand-crafted level chunks:** Treat designed rooms as WFC modules with their exits as N/E/S/W sockets for roguelike replayability with authored combat spaces.
- **Filling around set pieces:** Pre-place a castle or player spawn via `collapse(cell, module)` before `run()`. Always check `(domain[cell] & (1 << module)) != 0` first because forced picks bypass that check.
- **Irregular grids:** The same socket-matching propagation applies to irregular town meshes (as in Townscaper) and 3D island tiles (as in Bad North).
