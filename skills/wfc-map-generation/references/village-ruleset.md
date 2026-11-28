# Village Two-Pass Ruleset Reference

## Pass 1: Layout Grid (8 x 6 cells, 32 px each)

- **14 modules total:**
  - 11 road modules: every combination of 2, 3, or 4 connected sides (no dead ends).
  - 1 house module: sockets `[G, G, D, G]`, weight `1.6`.
  - 1 tree module: sockets `[G, G, G, G]`, weight `1.4`.
  - 1 grass module: sockets `[G, G, G, G]`, weight `2.2`.
- **Road weights (`0.3 * base`):**
  - Straight (N-S, E-W): `0.3 * 1.4 = 0.42`
  - Corner (NE, NW, ES, SW): `0.3 * 0.7 = 0.21`
  - T-junction (3 sides): `0.3 * 0.3 = 0.09`
  - Crossing (4 sides): `0.3 * 0.08 = 0.024`
- **Sockets & fit pairs (bidirectional):** `R-R`, `s-G`, `s-s`, `G-G`, `s-D`, `D-R`.
- **Map edge & unary rules:** No edge socket ban in Pass 1 (roads may exit the map). Houses are banned from the bottom row (`y == height - 1`).
- **Start pick:** Forced `house` in one of the 4 center cells (`x in {w/2 - 1, w/2}`, `y in {h/2 - 1, h/2}`).

## Pass 2: Detail Grid (32 x 24 spots, 8 px each, 4 x 4 per cell)

"Within `n` spots" uses Chebyshev distance (a `(2n + 1) x (2n + 1)` square including diagonals).

| Module | Weight | Placement Condition |
| --- | --- | --- |
| `empty` | `2.6` | Allowed everywhere |
| `pebble` | `0.18` | Dirt spots only (not on house/tree cells) |
| `flower` | `2.2` | Grass within 1 spot of a house; blocked in overhang row |
| `bush` | `0.7` | Grass within 1 spot of a tree; blocked in overhang row |
| `mushroom` | `0.1` | Grass within 1 spot of a tree; blocked in overhang row |
| `tuft` | `1.6` / `0.15` | Grass with 4-way dirt neighbor (`1.6`) or open grass (`0.15`); blocked in overhang row |
| `fence` (4 pieces) | `1.2` each | Grass with dirt directly above or below (not house/tree) and house within 3 spots; blocked in overhang row |

- **House/tree footprint:** Only `empty` allowed on house or tree cells.
- **Overhang rule:** In the spot row directly above a house or tree cell, roofs and tree crowns hang over; only `empty` and `pebble` are allowed.
- **Fence sockets (N, E, S, W):**
  - Left end: `[f, a1, f, n]`
  - Middle 1: `[f, b1, f, a2]`
  - Middle 2: `[f, c1, f, b2]`
  - Right end: `[f, n, f, c2]`
  - Fit pairs: `n-n`, `n-f`, `a1-a2`, `b1-b2`, `c1-a2`, `c1-c2` (`f-f` never fits, preventing stacked fences; runs are always 4, 6, 8... spots long).
  - Map edges count as socket `n`.
- **Start pick:** Grass spot (outside house/tree cells) closest to the first house's front door `(fx * 4 + 2, fy * 4 + 4)`; ties broken in row-major order.

## Verified Baseline (200 Layout Seeds + 12 Detail Seeds)

- 200/200 layout seeds solve with 0 contradictions (1,226 houses, all with a road below).
- 12/12 detail seeds solve: 12 fence pieces (3 runs, min length 4), 213 flowers, 142 pebbles, 109 bushes, 15 mushrooms, 609 tufts.
