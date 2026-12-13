"""Wave Function Collapse (WFC) solver on a 2D grid of cells.

Exact Python port of the SpriteCook Godot 4.6 solver (`wfc.gd`), using the same
Park-Miller LCG random generator so identical seeds produce identical maps.

Every module has a weight and four side sockets in order (N, E, S, W).
Two adjacent cells may touch only when their shared sockets appear in `fit_pairs`.
Each cell's remaining options are stored as a bitmask (bit `m` set => module `m`
is still allowed).
"""

from __future__ import annotations

import math
from typing import Any

# Direction vectors in N, E, S, W order (dx, dy)
DIRS: tuple[tuple[int, int], ...] = ((0, -1), (1, 0), (0, 1), (-1, 0))


class WFC:
    """Bitmask-based Wave Function Collapse solver with frontier growth."""

    def __init__(self) -> None:
        self.width: int = 0
        self.height: int = 0
        self.modules: list[dict[str, Any]] = []
        self.fits: dict[str, bool] = {}
        self.domain: list[int] = []
        self.weights: list[list[float]] = []
        self.result: list[int] = []
        self.steps: list[tuple[int, int]] = []
        self.noise: float = 0.05
        self.meta: dict[str, Any] = {}
        self._allowed: list[list[int]] = []
        self._entropy: list[float] = []
        self._touched: list[int] = []
        self._state: int = 1

    def setup(
        self,
        w: int,
        h: int,
        mods: list[dict[str, Any]],
        fit_pairs: list[tuple[str, str]] | list[list[str]],
        seed: int,
    ) -> None:
        """Initialize grid dimensions, modules, socket compatibility, and RNG."""
        self.width = w
        self.height = h
        self.modules = mods
        self.fits.clear()
        for a, b in fit_pairs:
            self.fits[f"{a} {b}"] = True
            self.fits[f"{b} {a}"] = True

        n_mods = len(mods)
        self._allowed = []
        for d in range(4):
            opp = (d + 2) % 4
            row: list[int] = []
            for a in range(n_mods):
                mask = 0
                sa = mods[a]["sockets"][d]
                for b in range(n_mods):
                    sb = mods[b]["sockets"][opp]
                    if f"{sa} {sb}" in self.fits:
                        mask |= 1 << b
                row.append(mask)
            self._allowed.append(row)

        base_weights = [float(m["weight"]) for m in mods]
        total_cells = w * h
        full_mask = (1 << n_mods) - 1
        self.domain = [full_mask] * total_cells
        self.weights = [list(base_weights) for _ in range(total_cells)]
        self.result = [-1] * total_cells
        self.steps = []
        self._entropy = [-1.0] * total_cells
        self._touched = [0] * total_cells
        # Godot posmod(seed, 2147483646) + 1
        self._state = (seed % 2147483646) + 1

    def rand(self) -> float:
        """Park-Miller LCG matching `wfc.gd`."""
        self._state = (self._state * 48271) % 2147483647
        return float(self._state) / 2147483647.0

    def ban(self, cell: int, m: int) -> None:
        """Remove module `m` from `cell`'s domain."""
        self.domain[cell] &= ~(1 << m)
        self._entropy[cell] = -1.0

    def ban_edges(self, edge_socket: str) -> None:
        """Treat map borders as virtual neighbors with `edge_socket` on every side."""
        w, h = self.width, self.height
        n_mods = len(self.modules)
        for y in range(h):
            for x in range(w):
                for d in range(4):
                    dx, dy = DIRS[d]
                    qx, qy = x + dx, y + dy
                    if 0 <= qx < w and 0 <= qy < h:
                        continue
                    cell = y * w + x
                    for m in range(n_mods):
                        if f"{self.modules[m]['sockets'][d]} {edge_socket}" not in self.fits:
                            self.ban(cell, m)

    def propagate(self, stack: list[int]) -> bool:
        """Propagate domain constraints until fixpoint. Returns False on contradiction."""
        w, h = self.width, self.height
        n_mods = len(self.modules)
        domain = self.domain
        allowed = self._allowed
        entropy_cache = self._entropy

        while stack:
            c = stack.pop()
            px = c % w
            py = c // w
            dom_c = domain[c]
            for d in range(4):
                dx, dy = DIRS[d]
                qx, qy = px + dx, py + dy
                if qx < 0 or qy < 0 or qx >= w or qy >= h:
                    continue
                ok = 0
                allowed_d = allowed[d]
                for a in range(n_mods):
                    if dom_c & (1 << a):
                        ok |= allowed_d[a]
                n = qy * w + qx
                keep = domain[n] & ok
                if keep == 0:
                    return False
                if keep != domain[n]:
                    domain[n] = keep
                    entropy_cache[n] = -1.0
                    stack.append(n)
        return True

    def propagate_all(self) -> bool:
        """Run initial constraint propagation over every cell."""
        return self.propagate(list(range(self.width * self.height)))

    def entropy(self, cell: int) -> float:
        """Shannon entropy over currently allowed module weights for `cell`."""
        if self._entropy[cell] < 0.0:
            total = 0.0
            acc = 0.0
            dom = self.domain[cell]
            ws = self.weights[cell]
            for m in range(len(self.modules)):
                if dom & (1 << m):
                    w = ws[m]
                    total += w
                    acc += w * math.log(w)
            self._entropy[cell] = max(0.0, math.log(total) - acc / total)
        return self._entropy[cell]

    def pick_cell(self) -> int:
        """Pick open cell with lowest (entropy + random * noise), preferring frontier."""
        best = -1
        best_key = math.inf
        total_cells = self.width * self.height
        for frontier_only in (True, False):
            for c in range(total_cells):
                if self.result[c] >= 0 or (frontier_only and self._touched[c] == 0):
                    continue
                key = self.entropy(c) + self.rand() * self.noise
                if key < best_key:
                    best_key = key
                    best = c
            if best >= 0:
                return best
        return -1

    def collapse(self, cell: int, forced: int = -1) -> bool:
        """Collapse `cell` to `forced` module (or weighted random) and propagate."""
        m = forced
        n_mods = len(self.modules)
        if m < 0:
            dom = self.domain[cell]
            if dom == 0:
                return False
            ws = self.weights[cell]
            total = 0.0
            for i in range(n_mods):
                if dom & (1 << i):
                    total += ws[i]
            r = self.rand() * total
            for i in range(n_mods):
                if dom & (1 << i):
                    m = i
                    r -= ws[i]
                    if r < 0.0:
                        break
        if m < 0:
            return False

        self.domain[cell] = 1 << m
        self._entropy[cell] = 0.0
        self.result[cell] = m
        self.steps.append((cell, m))

        px = cell % self.width
        py = cell // self.width
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                qx, qy = px + dx, py + dy
                if 0 <= qx < self.width and 0 <= qy < self.height:
                    self._touched[qy * self.width + qx] = 1

        return self.propagate([cell])

    def run(self, start: int, start_module: int = -1) -> bool:
        """Run WFC outward from `start` until all cells collapse or a contradiction occurs."""
        if not self.collapse(start, start_module):
            return False
        while True:
            c = self.pick_cell()
            if c < 0:
                return True
            if not self.collapse(c):
                return False

    def remaining_count(self, cell: int) -> int:
        """Return number of candidate modules remaining in `cell` (for debug views)."""
        return self.domain[cell].bit_count()
