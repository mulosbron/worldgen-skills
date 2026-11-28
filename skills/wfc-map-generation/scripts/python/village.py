"""Two-pass Wave Function Collapse village generator.

Exact Python port of the SpriteCook Godot 4.6 generator (`village.gd`):
- Pass 1 (`layout`): 32 px cells (default 8x6) with 14 modules (11 roads, house, tree, grass).
- Dual-grid ground (`ground`): 2x2 corners per cell distinguishing grass vs. dirt lanes + front paths.
- Pass 2 (`details`): 8 px spots (4x4 per layout cell, default 32x24) with 10 detail modules
  constrained by the finished layout and overhang rules.
"""

from __future__ import annotations

from typing import Any

from wfc import DIRS, WFC

DIR_NAMES: tuple[str, ...] = ("N", "E", "S", "W")
SPOTS: int = 4  # spots per cell side in pass 2

# Pass 1 sockets: R = road continues, s = side of road, G = plain ground, D = front door.
LAYOUT_FITS: list[tuple[str, str]] = [
    ("R", "R"),
    ("s", "G"),
    ("s", "s"),
    ("G", "G"),
    ("s", "D"),
    ("D", "R"),
]

# Pass 2 modules: fence runs start with left end (1), pairs of middles (2, 3), right end (4).
# N/S socket `f` never touches `f`, so fences never stack vertically.
DETAILS: list[dict[str, Any]] = [
    {"kind": "empty", "sockets": ["n", "n", "n", "n"], "weight": 2.6},
    {"kind": "fence", "part": "left", "sockets": ["f", "a1", "f", "n"], "weight": 1.2},
    {"kind": "fence", "part": "mid1", "sockets": ["f", "b1", "f", "a2"], "weight": 1.2},
    {"kind": "fence", "part": "mid2", "sockets": ["f", "c1", "f", "b2"], "weight": 1.2},
    {"kind": "fence", "part": "right", "sockets": ["f", "n", "f", "c2"], "weight": 1.2},
    {"kind": "flower", "sockets": ["n", "n", "n", "n"], "weight": 2.2},
    {"kind": "mushroom", "sockets": ["n", "n", "n", "n"], "weight": 0.1},
    {"kind": "tuft", "sockets": ["n", "n", "n", "n"], "weight": 0.15},
    {"kind": "pebble", "sockets": ["n", "n", "n", "n"], "weight": 0.18},
    {"kind": "bush", "sockets": ["n", "n", "n", "n"], "weight": 0.7},
]

DETAIL_FITS: list[tuple[str, str]] = [
    ("n", "n"),
    ("n", "f"),
    ("a1", "a2"),
    ("b1", "b2"),
    ("c1", "a2"),
    ("c1", "c2"),
]


def _combinations(items: list[int], k: int) -> list[list[int]]:
    if k == 0:
        return [[]]
    out: list[list[int]] = []
    for i in range(len(items)):
        for rest in _combinations(items[i + 1 :], k - 1):
            out.append([items[i]] + rest)
    return out


def layout_modules() -> list[dict[str, Any]]:
    """Build the 14 village layout modules (11 roads + house + tree + grass)."""
    mods: list[dict[str, Any]] = []
    base_road_weights = {2: 0.7, 3: 0.3, 4: 0.08}
    for k in (2, 3, 4):
        for combo in _combinations([0, 1, 2, 3], k):
            straight = k == 2 and (combo == [0, 2] or combo == [1, 3])
            w = 1.4 if straight else base_road_weights[k]
            sockets = ["R" if d in combo else "s" for d in range(4)]
            mods.append(
                {
                    "kind": "road",
                    "conn": combo,
                    "sockets": sockets,
                    "weight": 0.3 * w,
                }
            )
    mods.append({"kind": "house", "conn": [], "sockets": ["G", "G", "D", "G"], "weight": 1.6})
    mods.append({"kind": "tree", "conn": [], "sockets": ["G", "G", "G", "G"], "weight": 1.4})
    mods.append({"kind": "grass", "conn": [], "sockets": ["G", "G", "G", "G"], "weight": 2.2})
    return mods


def layout(w: int, h: int, seed: int) -> WFC | None:
    """Solve Pass 1 (layout grid). Retries up to 50 times on contradiction."""
    mods = layout_modules()
    house = len(mods) - 3
    for attempt in range(50):
        wfc = WFC()
        wfc.setup(w, h, mods, LAYOUT_FITS, seed * 1000 + attempt)
        wfc.noise = 0.05
        for x in range(w):
            wfc.ban((h - 1) * w + x, house)  # a door can't face the map edge
        if not wfc.propagate_all():
            continue
        sx = w // 2 - 1 + int(wfc.rand() * 2.0)
        sy = h // 2 - 1 + int(wfc.rand() * 2.0)
        if wfc.run(sy * w + sx, house):
            wfc.meta["attempt"] = attempt
            return wfc
    return None


def ground(lay: WFC) -> list[list[bool]]:
    """Build dual-grid corners (2*w+1 by 2*h+1): True = grass, False = dirt."""
    w, h = lay.width, lay.height
    g: list[list[bool]] = [[True] * (w * 2 + 1) for _ in range(h * 2 + 1)]
    for y in range(h):
        for x in range(w):
            m = lay.modules[lay.result[y * w + x]]
            if m["kind"] == "road":
                g[y * 2 + 1][x * 2 + 1] = False
                for d in m["conn"]:
                    vx, vy = DIRS[d]
                    g[y * 2 + 1 + vy][x * 2 + 1 + vx] = False
            if (
                m["kind"] == "house"
                and y + 1 < h
                and lay.modules[lay.result[(y + 1) * w + x]]["kind"] == "road"
            ):
                g[y * 2 + 2][x * 2 + 1] = False  # front path runs up to the door
                g[y * 2 + 3][x * 2 + 1] = False
    return g


def details(lay: WFC, seed: int) -> WFC | None:
    """Solve Pass 2 (4x4 detail spots per layout cell) conditioned on Pass 1."""
    w = lay.width * SPOTS
    h = lay.height * SPOTS
    g = ground(lay)
    kind: list[str] = []
    grass: list[bool] = []
    for y in range(h):
        for x in range(w):
            kind.append(lay.modules[lay.result[(y // SPOTS) * lay.width + (x // SPOTS)]]["kind"])
            grass.append(g[y // 2 + y % 2][x // 2 + x % 2])

    def near(y: int, x: int, what: str, r: int) -> bool:
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if 0 <= yy < h and 0 <= xx < w and kind[yy * w + xx] == what:
                    return True
        return False

    wfc = WFC()
    wfc.setup(w, h, DETAILS, DETAIL_FITS, seed)
    wfc.noise = 0.3

    for y in range(h):
        for x in range(w):
            c = y * w + x
            allowed: dict[int, float] = {0: 2.6}
            k = kind[c]
            if k != "house" and k != "tree":
                if not grass[c]:
                    allowed[8] = 0.18  # pebbles only lie on dirt
                else:
                    # Row directly above a house or tree (roof/crown overhangs it)
                    low = y + 1 < h and kind[c + w] in ("house", "tree") and kind[c + w] != k
                    edge = False
                    for vx, vy in DIRS:
                        qx, qy = x + vx, y + vy
                        if 0 <= qx < w and 0 <= qy < h and not grass[qy * w + qx]:
                            edge = True
                    if not low:
                        allowed[7] = 1.6 if edge else 0.15  # tufts, mostly along path edges
                    dirt_below = (
                        y + 1 < h
                        and kind[c + w] not in ("house", "tree")
                        and not grass[c + w]
                    )
                    dirt_above = (
                        y > 0
                        and kind[c - w] not in ("house", "tree")
                        and not grass[c - w]
                    )
                    if (dirt_below or dirt_above) and near(y, x, "house", 3) and not low:
                        for f in (1, 2, 3, 4):
                            allowed[f] = 1.2  # yard fences line a road
                    if near(y, x, "house", 1) and not low:
                        allowed[5] = 2.2  # flowers only grow near houses
                    if near(y, x, "tree", 1) and not low:
                        allowed[6] = 0.1  # mushrooms by trees
                        allowed[9] = 0.7  # bushes by trees

            ws = wfc.weights[c]
            for m in range(len(DETAILS)):
                if m in allowed:
                    ws[m] = allowed[m]
                else:
                    wfc.ban(c, m)
            wfc.weights[c] = ws

    wfc.ban_edges("n")
    if not wfc.propagate_all():
        return None

    # Grow from the grass spot nearest the first house's front door
    first = lay.steps[0][0]
    door_x = (first % lay.width) * SPOTS + 2
    door_y = (first // lay.width) * SPOTS + SPOTS
    start = -1
    best = 1 << 30
    for c in range(w * h):
        if kind[c] in ("house", "tree") or not grass[c]:
            continue
        dx = (c % w) - door_x
        dy = (c // w) - door_y
        dist_sq = dx * dx + dy * dy
        if dist_sq < best:
            best = dist_sq
            start = c

    if start < 0 or not wfc.run(start):
        return None
    wfc.meta["kind"] = kind
    wfc.meta["grass"] = grass
    return wfc
