"""Debug renderers (ASCII + PNG) for two-pass WFC village maps.

Supports:
- Text/ASCII layout and detail map visualization in the terminal.
- Color-coded PNG sprite/tile preview (cheapest-first debug art before real sprites).
- Entropy / remaining-options debug snapshot after `k` collapse steps.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from village import DETAILS, SPOTS, details, ground, layout
from wfc import WFC

# Road box-drawing glyphs keyed by sorted connection tuple (N=0, E=1, S=2, W=3)
ROAD_GLYPHS: dict[tuple[int, ...], str] = {
    (0, 2): "|",
    (1, 3): "-",
    (0, 1): "L",
    (1, 2): "r",
    (2, 3): "7",
    (0, 3): "J",
    (0, 1, 2): "├",
    (1, 2, 3): "┬",
    (0, 2, 3): "┤",
    (0, 1, 3): "┴",
    (0, 1, 2, 3): "+",
}

DETAIL_GLYPHS: dict[str, str] = {
    "empty": ".",
    "fence": "=",
    "flower": "*",
    "mushroom": "m",
    "tuft": ",",
    "pebble": "o",
    "bush": "#",
}


def render_layout_ascii(lay: WFC) -> str:
    """Render Pass 1 layout grid as compact ASCII."""
    lines: list[str] = []
    for y in range(lay.height):
        row: list[str] = []
        for x in range(lay.width):
            m = lay.modules[lay.result[y * lay.width + x]]
            k = m["kind"]
            if k == "house":
                row.append("H")
            elif k == "tree":
                row.append("T")
            elif k == "grass":
                row.append(".")
            else:
                row.append(ROAD_GLYPHS.get(tuple(sorted(m["conn"])), "+"))
        lines.append(" ".join(row))
    return "\n".join(lines)


def render_details_ascii(lay: WFC, det: WFC) -> str:
    """Render Pass 2 32x24 detail grid with houses, trees, dirt, and details."""
    kind: list[str] = det.meta["kind"]
    grass: list[bool] = det.meta["grass"]
    lines: list[str] = []
    for y in range(det.height):
        row: list[str] = []
        for x in range(det.width):
            c = y * det.width + x
            if kind[c] == "house":
                row.append("H")
            elif kind[c] == "tree":
                row.append("T")
            else:
                mk = DETAILS[det.result[c]]["kind"]
                if mk == "empty":
                    row.append("." if grass[c] else ":")
                else:
                    row.append(DETAIL_GLYPHS[mk])
        lines.append("".join(row))
    return "\n".join(lines)


def render_village_png(
    lay: WFC,
    det: WFC | None,
    output_path: str | Path,
    spot_px: int = 8,
) -> Path:
    """Render a colored-shape debug PNG (8 px per spot = 32 px per layout cell)."""
    from PIL import Image, ImageDraw

    w_spots = lay.width * SPOTS
    h_spots = lay.height * SPOTS
    img = Image.new("RGB", (w_spots * spot_px, h_spots * spot_px), (94, 158, 72))
    draw = ImageDraw.Draw(img)

    g = ground(lay)
    # 1. Ground layer (grass vs dirt spots)
    for sy in range(h_spots):
        for sx in range(w_spots):
            is_grass = g[sy // 2 + sy % 2][sx // 2 + sx % 2]
            color = (106, 170, 82) if is_grass else (188, 154, 108)
            x0, y0 = sx * spot_px, sy * spot_px
            draw.rectangle([x0, y0, x0 + spot_px - 1, y0 + spot_px - 1], fill=color)

    # 2. Detail sprites (Pass 2)
    if det is not None:
        detail_colors: dict[str, tuple[int, int, int]] = {
            "fence": (132, 88, 48),
            "flower": (235, 92, 140),
            "mushroom": (214, 62, 54),
            "tuft": (72, 132, 56),
            "pebble": (136, 128, 118),
            "bush": (48, 108, 48),
        }
        for sy in range(det.height):
            for sx in range(det.width):
                mk = DETAILS[det.result[sy * det.width + sx]]["kind"]
                if mk == "empty":
                    continue
                x0, y0 = sx * spot_px, sy * spot_px
                pad = max(1, spot_px // 4)
                col = detail_colors[mk]
                if mk == "fence":
                    draw.rectangle(
                        [x0, y0 + pad, x0 + spot_px - 1, y0 + spot_px - pad],
                        fill=col,
                    )
                else:
                    draw.ellipse(
                        [x0 + pad, y0 + pad, x0 + spot_px - pad, y0 + spot_px - pad],
                        fill=col,
                    )

    # 3. Houses & trees (drawn sorted top-to-bottom by bottom edge, overhanging row above)
    cell_px = SPOTS * spot_px
    for cy in range(lay.height):
        for cx in range(lay.width):
            m = lay.modules[lay.result[cy * lay.width + cx]]
            x0, y0 = cx * cell_px, cy * cell_px
            if m["kind"] == "house":
                # Walls
                draw.rectangle(
                    [x0 + 3, y0 + 4, x0 + cell_px - 4, y0 + cell_px - 2],
                    fill=(232, 218, 192),
                    outline=(92, 68, 52),
                )
                # Overhanging roof
                draw.polygon(
                    [
                        (x0 + 1, y0 + 8),
                        (x0 + cell_px // 2, y0 - spot_px + 2),
                        (x0 + cell_px - 2, y0 + 8),
                    ],
                    fill=(178, 72, 54),
                    outline=(92, 38, 30),
                )
                # Front door at bottom center
                dw = max(4, spot_px)
                dx0 = x0 + (cell_px - dw) // 2
                draw.rectangle(
                    [dx0, y0 + cell_px - spot_px - 1, dx0 + dw, y0 + cell_px - 2],
                    fill=(104, 62, 34),
                )
            elif m["kind"] == "tree":
                # Trunk
                tw = max(4, spot_px // 2)
                tx0 = x0 + (cell_px - tw) // 2
                draw.rectangle(
                    [tx0, y0 + cell_px // 2, tx0 + tw, y0 + cell_px - 3],
                    fill=(112, 74, 44),
                )
                # Overhanging crown
                draw.ellipse(
                    [x0 + 2, y0 - spot_px + 2, x0 + cell_px - 3, y0 + cell_px - spot_px],
                    fill=(44, 114, 52),
                    outline=(28, 78, 34),
                )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def remaining_options_grid(w: int, h: int, seed: int, max_steps: int) -> list[list[int]]:
    """Replay Pass 1 for `max_steps` picks and return remaining option count per cell."""
    from village import LAYOUT_FITS, layout_modules

    mods = layout_modules()
    house = len(mods) - 3
    wfc = WFC()
    wfc.setup(w, h, mods, LAYOUT_FITS, seed * 1000)
    wfc.noise = 0.05
    for x in range(w):
        wfc.ban((h - 1) * w + x, house)
    wfc.propagate_all()

    sx = w // 2 - 1 + int(wfc.rand() * 2.0)
    sy = h // 2 - 1 + int(wfc.rand() * 2.0)
    if max_steps > 0:
        wfc.collapse(sy * w + sx, house)
    for _ in range(max(0, max_steps - 1)):
        c = wfc.pick_cell()
        if c < 0:
            break
        if not wfc.collapse(c):
            break

    grid: list[list[int]] = []
    for y in range(h):
        grid.append([wfc.remaining_count(y * w + x) for x in range(w)])
    return grid
