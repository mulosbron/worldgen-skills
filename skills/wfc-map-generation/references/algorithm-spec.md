# WFC Algorithm Specification

## Core Data Structures

- **Domain bitmask:** Each cell stores a 64-bit integer where bit `m` is `1` if module `m` is still allowed (supports up to 62 modules in signed GDScript `int`, 64 in C# `ulong`, arbitrary precision in Python).
- **Precomputed compatibility table (`_allowed[d][a]`):** Built once during `setup()`. Bit `b` is set if `(modules[a].sockets[d], modules[b].sockets[(d + 2) % 4])` appears in `fit_pairs` (symmetric). Directions are ordered `N=0, E=1, S=2, W=3`.
- **Per-cell weights:** Initialized from module weights and customizable per cell (used heavily in Pass 2 to modulate tuft/flower/fence probabilities from Pass 1 context).
- **Frontier mask (`_touched`):** Marks the 8-neighborhood around every collapsed cell so the map grows outward as a single connected region rather than scattering picks across the grid.

## Shannon Entropy & Tie-Breaking

For a cell with currently allowed modules $M$ and total weight $W = \sum_{m \in M} w_m$:

$$H(c) = \max\left(0,\; \ln(W) - \frac{\sum_{m \in M} w_m \ln(w_m)}{W}\right)$$

At every `pick_cell()` call, each candidate open cell receives a fresh tie-break key:

$$\text{key}(c) = H(c) + \text{rand}() \times \text{noise}$$

- Pass 1 (layout): `noise = 0.05`
- Pass 2 (details): `noise = 0.3`

Only open cells with `_touched[c] == 1` compete; if none remain while uncollapsed cells still exist, all open cells compete.

## Deterministic RNG (Park-Miller LCG)

Using the exact same Park-Miller generator across GDScript, Python, and C# ensures identical seeds produce bit-for-bit identical maps across languages:

```
state = (seed mod 2147483646) + 1
rand():
    state = (state * 48271) mod 2147483647
    return state / 2147483647.0
```

On contradiction (any cell domain becomes `0` during propagation), Pass 1 restarts with `seed * 1000 + attempt` (up to 50 attempts).

## Dual-Grid Ground Conversion

Pass 1 produces an `w x h` grid of 32 px cells. To render 2-spot (16 px) dirt lanes and front paths cleanly:

- Allocate a `(2*w + 1) x (2*h + 1)` boolean corner grid initialized to `true` (grass).
- For every road cell `(x, y)`, set center corner `(2*x + 1, 2*y + 1)` to `false` (dirt), and for each connected direction `d`, set `(2*x + 1 + dx, 2*y + 1 + dy)` to `false`.
- For every house cell `(x, y)` with a road directly below at `(x, y + 1)`, set `(2*x + 1, 2*y + 2)` and `(2*x + 1, 2*y + 3)` to `false` to carve the 2-spot front path to the door.
- Each 8 px detail spot `(sx, sy)` reads its ground state from corner `(sx // 2 + sx % 2, sy // 2 + sy % 2)`.
