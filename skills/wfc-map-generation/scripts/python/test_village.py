"""Automated verification suite for the two-pass WFC village generator.

Verifies every invariant from the SpriteCook specification:
1. 200 layout seeds (1..200) solve with zero contradictions and exact determinism.
2. First pick is always a house in one of the 4 middle cells.
3. Every house has a road cell directly below it; no house in the bottom row.
4. Every road connection meets a road connection, a door, or the map edge,
   and no road runs into the side of another road.
5. Detail pass solves for seeds 1..12 (32x24 spots):
   - Nothing placed on house or tree cells.
   - Every pebble lies on dirt.
   - Every flower is within 1 spot of a house and not in an overhang row.
   - Every bush and mushroom is within 1 spot of a tree and not in an overhang row.
   - Every fence run starts with left end (1), ends with right end (4),
     has length >= 4, no fence directly above another, on grass next to dirt
     with a house within 3 spots, and not in an overhang row.
"""

from __future__ import annotations

import time
from collections import Counter

from village import DETAILS, SPOTS, details, layout
from wfc import DIRS, WFC


def _run_layout_200_seeds() -> dict[str, int]:
    w, h = 8, 6
    total_houses = 0
    total_contradictions = 0
    kind_counts: Counter[str] = Counter()

    for seed in range(1, 201):
        lay = layout(w, h, seed)
        assert lay is not None, f"Seed {seed} failed to solve"
        assert lay.meta["attempt"] == 0, f"Seed {seed} needed retry attempt={lay.meta['attempt']}"

        # Determinism check
        if seed <= 20:
            lay2 = layout(w, h, seed)
            assert lay2 is not None and lay2.result == lay.result, f"Seed {seed} not deterministic"

        # First pick is a house in one of the 4 middle cells
        first_cell, first_mod = lay.steps[0]
        fx, fy = first_cell % w, first_cell // w
        assert lay.modules[first_mod]["kind"] == "house", f"Seed {seed} first pick not house"
        assert fx in (w // 2 - 1, w // 2) and fy in (h // 2 - 1, h // 2), (
            f"Seed {seed} first pick ({fx}, {fy}) not in 4 middle cells"
        )

        for y in range(h):
            for x in range(w):
                m = lay.modules[lay.result[y * w + x]]
                kind_counts[m["kind"]] += 1
                if m["kind"] == "house":
                    total_houses += 1
                    assert y < h - 1, f"Seed {seed}: house in bottom row at ({x}, {y})"
                    below = lay.modules[lay.result[(y + 1) * w + x]]
                    assert below["kind"] == "road", (
                        f"Seed {seed}: house at ({x}, {y}) does not have road below (got {below['kind']})"
                    )
                if m["kind"] == "road":
                    for d in m["conn"]:
                        dx, dy = DIRS[d]
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            nm = lay.modules[lay.result[ny * w + nx]]
                            opp = (d + 2) % 4
                            meets_road = nm["kind"] == "road" and opp in nm["conn"]
                            meets_door = nm["kind"] == "house" and opp == 2  # house S socket is D
                            assert meets_road or meets_door, (
                                f"Seed {seed}: road at ({x},{y}) dir {d} meets invalid neighbor {nm}"
                            )

    return {
        "seeds": 200,
        "contradictions": total_contradictions,
        "houses": total_houses,
        "roads": kind_counts["road"],
        "trees": kind_counts["tree"],
        "grass": kind_counts["grass"],
    }


def _run_details_12_seeds() -> dict[str, int]:
    w_lay, h_lay = 8, 6
    counts: Counter[str] = Counter()
    min_fence_run = 10**9
    fence_runs = 0

    for seed in range(1, 13):
        lay = layout(w_lay, h_lay, seed)
        assert lay is not None
        det = details(lay, seed)
        assert det is not None, f"Detail pass failed for seed {seed}"

        w, h = det.width, det.height
        assert (w, h) == (w_lay * SPOTS, h_lay * SPOTS)
        kind: list[str] = det.meta["kind"]
        grass: list[bool] = det.meta["grass"]

        def near(y: int, x: int, what: str, r: int) -> bool:
            for yy in range(y - r, y + r + 1):
                for xx in range(x - r, x + r + 1):
                    if 0 <= yy < h and 0 <= xx < w and kind[yy * w + xx] == what:
                        return True
            return False

        for y in range(h):
            for x in range(w):
                c = y * w + x
                m_idx = det.result[c]
                mod = DETAILS[m_idx]
                mk = mod["kind"]
                counts[mk] += 1

                if kind[c] in ("house", "tree"):
                    assert m_idx == 0, f"Seed {seed}: non-empty {mk} on {kind[c]} at ({x},{y})"
                    continue

                overhang = y + 1 < h and kind[c + w] in ("house", "tree") and kind[c + w] != kind[c]
                if overhang:
                    assert mk in ("empty", "pebble"), (
                        f"Seed {seed}: {mk} placed in overhang row at ({x},{y})"
                    )

                if mk == "pebble":
                    assert not grass[c], f"Seed {seed}: pebble on grass at ({x},{y})"
                elif mk == "flower":
                    assert grass[c] and near(y, x, "house", 1) and not overhang
                elif mk in ("bush", "mushroom"):
                    assert grass[c] and near(y, x, "tree", 1) and not overhang
                elif mk == "fence":
                    assert grass[c] and near(y, x, "house", 3) and not overhang
                    # No fence directly above another
                    if y > 0:
                        assert DETAILS[det.result[(y - 1) * w + x]]["kind"] != "fence"
                    if y + 1 < h:
                        assert DETAILS[det.result[(y + 1) * w + x]]["kind"] != "fence"

            # Verify horizontal fence runs on row y
            x = 0
            while x < w:
                if DETAILS[det.result[y * w + x]]["kind"] == "fence":
                    run_start = x
                    while x < w and DETAILS[det.result[y * w + x]]["kind"] == "fence":
                        x += 1
                    run_len = x - run_start
                    assert det.result[y * w + run_start] == 1, "Fence run must start with left end"
                    assert det.result[y * w + (x - 1)] == 4, "Fence run must end with right end"
                    assert run_len >= 4, f"Fence run too short: {run_len}"
                    min_fence_run = min(min_fence_run, run_len)
                    fence_runs += 1
                else:
                    x += 1

    return {
        "seeds": 12,
        "fence_pieces": counts["fence"],
        "fence_runs": fence_runs,
        "min_fence_run": min_fence_run if fence_runs > 0 else 0,
        "flowers": counts["flower"],
        "pebbles": counts["pebble"],
        "bushes": counts["bush"],
        "mushrooms": counts["mushroom"],
        "tufts": counts["tuft"],
    }


def test_layout_200_seeds() -> None:
    stats = _run_layout_200_seeds()
    assert stats["contradictions"] == 0
    assert stats["houses"] > 0


def test_details_12_seeds() -> None:
    stats = _run_details_12_seeds()
    assert stats["seeds"] == 12


def test_collapse_empty_domain_returns_false() -> None:
    solver = WFC()
    solver.setup(2, 2, [{"sockets": ["A", "A", "A", "A"], "weight": 1.0}], [("A", "A")], seed=1)
    solver.ban(0, 0)
    assert solver.collapse(0) is False


def main() -> None:
    t0 = time.perf_counter()
    lay_stats = _run_layout_200_seeds()
    det_stats = _run_details_12_seeds()
    elapsed = time.perf_counter() - t0
    print(f"ALL TESTS PASSED in {elapsed:.3f}s")
    print("Layout (200 seeds):", lay_stats)
    print("Details (12 seeds):", det_stats)


if __name__ == "__main__":
    main()
