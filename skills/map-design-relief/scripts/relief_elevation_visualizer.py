#!/usr/bin/env python3
"""
Procedural Physical Relief & Watershed Prototype Visualizer
Generates a demonstration hypsometric physical relief atlas PNG showing:
- Multi-tier bathymetry + continental shelf
- Continuous tectonic mountain ridgelines (no lonely blobs) with foothill transitions
- Directional hillshading
- Downhill-converging rivers (never splitting, never coast-to-coast)
- Prevailing wind & rain shadow annotations
"""

import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LightSource


def smooth_noise(shape, seed=42):
    rng = np.random.default_rng(seed)
    h, w = shape
    grid = np.zeros((h, w), dtype=float)
    for freq, amp in [(3, 0.55), (6, 0.28), (12, 0.14), (24, 0.07)]:
        small = rng.normal(0, 1, (freq + 2, freq + 2))
        y = np.linspace(0, freq, h)
        x = np.linspace(0, freq, w)
        yi = y.astype(int)
        xi = x.astype(int)
        yf = y - yi
        xf = x - xi
        # Smoothstep
        yf = yf * yf * (3 - 2 * yf)
        xf = xf * xf * (3 - 2 * xf)
        c00 = small[yi[:, None], xi[None, :]]
        c10 = small[yi[:, None] + 1, xi[None, :]]
        c01 = small[yi[:, None], xi[None, :] + 1]
        c11 = small[yi[:, None] + 1, xi[None, :] + 1]
        interp = (c00 * (1 - yf[:, None]) * (1 - xf[None, :]) +
                  c10 * yf[:, None] * (1 - xf[None, :]) +
                  c01 * (1 - yf[:, None]) * xf[None, :] +
                  c11 * yf[:, None] * xf[None, :])
        grid += interp * amp
    return (grid - grid.min()) / (grid.max() - grid.min() + 1e-9)


def trace_downhill_river(elev, start_y, start_x, max_steps=350):
    h, w = elev.shape
    path = [(start_y, start_x)]
    cy, cx = start_y, start_x
    visited = {(cy, cx)}
    for _ in range(max_steps):
        if elev[cy, cx] <= 0.42:  # Reached sea level
            break
        best = None
        best_val = elev[cy, cx]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and (ny, nx) not in visited:
                    if elev[ny, nx] < best_val:
                        best_val = elev[ny, nx]
                        best = (ny, nx)
        if best is None:
            break
        cy, cx = best
        visited.add((cy, cx))
        path.append((cy, cx))
    return path


def generate_map(output_png: Path, seed: int = 42) -> None:
    output_png.parent.mkdir(parents=True, exist_ok=True)
    h, w = 260, 380
    yy, xx = np.mgrid[0:h, 0:w]
    yn = (yy - h * 0.5) / (h * 0.5)
    xn = (xx - w * 0.5) / (w * 0.5)

    # Organic continent mask
    radial = np.sqrt((xn * 0.95) ** 2 + (yn * 1.15) ** 2)
    noise = smooth_noise((h, w), seed=seed)
    base_land = 0.88 - radial * 0.72 + (noise - 0.5) * 0.48

    # Tectonic north-south mountain ridgeline on the western-central spine
    ridge_center_x = -0.18 + 0.14 * np.sin(yn * 2.8)
    dist_to_ridge = np.abs(xn - ridge_center_x)
    ridge = np.exp(-(dist_to_ridge ** 2) / 0.022) * np.clip(1.0 - (yn ** 2) * 1.15, 0, 1) * 0.42

    elev = base_land + ridge * (base_land > 0.36)
    elev = np.clip(elev, 0.0, 1.0)

    # Custom physical atlas colormap (sea level at 0.42)
    colors = [
        (0.00, "#0B2545"),  # Trench
        (0.22, "#134074"),  # Deep ocean
        (0.35, "#2B6CB0"),  # Mid ocean
        (0.41, "#90D5FF"),  # Continental shelf
        (0.42, "#52B788"),  # Lowland green
        (0.54, "#95D5B2"),  # Upland green
        (0.64, "#E9C46A"),  # Plateau ochre
        (0.74, "#F4A261"),  # Foothills orange
        (0.84, "#A44A3F"),  # Mountain brick red
        (0.93, "#CBD5E1"),  # Alpine rock
        (1.00, "#F8FAFC"),  # Snow peak
    ]
    cmap = LinearSegmentedColormap.from_list("physical_atlas", colors)

    # Hillshading on land only
    ls = LightSource(azdeg=315, altdeg=40)
    rgb = cmap(elev)[:, :, :3]
    shaded = ls.shade_rgb(rgb, elev, vert_exag=3.2, blend_mode="soft")
    sea_mask = elev < 0.42
    final_img = np.where(sea_mask[:, :, None], rgb, shaded)

    # Trace downhill rivers from high mountain points
    high_pts = np.argwhere(elev > 0.80)
    rng = np.random.default_rng(seed + 7)
    rivers = []
    if len(high_pts) > 0:
        idx = rng.choice(len(high_pts), size=min(14, len(high_pts)), replace=False)
        for i in idx:
            sy, sx = high_pts[i]
            p = trace_downhill_river(elev, int(sy), int(sx))
            if len(p) > 25:
                rivers.append(p)

    fig, ax = plt.subplots(figsize=(10, 6.8), dpi=160)
    ax.imshow(final_img, origin="upper")
    ax.contour(elev, levels=[0.42], colors=["#1E293B"], linewidths=0.9)

    for path in rivers:
        ys, xs = zip(*path)
        ax.plot(xs, ys, color="#0F172A", linewidth=2.1, alpha=0.28)  # subtle shadow
        ax.plot(xs, ys, color="#00B4D8", linewidth=1.3, alpha=0.95)  # bright cyan river

    # Wind & Rain Shadow annotations
    ax.annotate("Prevailing Wind\n(Moist / Windward)", xy=(115, 115), xytext=(22, 95),
                color="#F8FAFC", fontsize=9, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#F8FAFC", lw=1.8),
                bbox=dict(boxstyle="round,pad=0.3", facecolor="#134074", edgecolor="#90D5FF", alpha=0.85))
    ax.text(235, 130, "Rain Shadow\n(Dry Plateau / Leeward)", color="#1E293B", fontsize=8.5,
            fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", facecolor="#E9C46A", edgecolor="#6D3B2F", alpha=0.88))

    ax.set_title("Sample Physical Relief Atlas (Hypsometry + Continental Shelf + Converging Rivers)",
                 fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(output_png, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Generated physical relief prototype: {output_png}")


def main():
    parser = argparse.ArgumentParser(description="Sample physical relief and watershed map PNG generator.")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate_map(Path(args.output), seed=args.seed)


if __name__ == "__main__":
    main()
