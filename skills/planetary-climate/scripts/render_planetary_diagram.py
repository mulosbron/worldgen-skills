#!/usr/bin/env python3
"""
Generate a clean planetary atmospheric circulation, ocean gyre, and Koppen
latitude-band reference diagram (PNG) for any prograde/retrograde planet with
1, 3, 5, or 7 circulation cells per hemisphere.
"""

import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def render_diagram(spin: str, cells: int, output_path: Path) -> None:
    is_prograde = spin == "prograde"
    cell_width = 90.0 / cells

    fig, ax = plt.subplots(figsize=(11, 7), dpi=160)
    ax.set_xlim(0, 100)
    ax.set_ylim(-90, 90)

    # Background latitude climate bands (approximate 3-cell Earth-like reference)
    band_colors = [
        (-90, -72, "#dbeafe", "EF Ice Cap"),
        (-72, -62, "#e0f2fe", "ET Tundra"),
        (-62, -50, "#ccfbf1", "Dfc Taiga"),
        (-50, -35, "#dcfce7", "C/D Temperate"),
        (-35, -15, "#fef3c7", "BWh/BSh Arid & Steppe"),
        (-15, 15, "#bbf7d0", "Af/Am/Aw Tropical (ITCZ)"),
        (15, 35, "#fef3c7", "BWh/BSh Arid & Steppe"),
        (35, 50, "#dcfce7", "C/D Temperate"),
        (50, 62, "#ccfbf1", "Dfc Taiga"),
        (62, 72, "#e0f2fe", "ET Tundra"),
        (72, 90, "#dbeafe", "EF Ice Cap"),
    ]
    for y0, y1, color, label in band_colors:
        rect = patches.Rectangle((0, y0), 100, y1 - y0, facecolor=color, edgecolor="none", alpha=0.55)
        ax.add_patch(rect)
        ax.text(98.5, (y0 + y1) / 2, label, ha="right", va="center", fontsize=7.5, color="#1e293b", fontweight="bold")

    # Draw cell boundaries & wind arrows
    for hemi in (1, -1):
        for idx in range(cells):
            lat0 = hemi * idx * cell_width
            lat1 = hemi * (idx + 1) * cell_width
            lat_mid = (lat0 + lat1) / 2.0

            ax.axhline(lat1, color="#64748b", linestyle="--", linewidth=0.7, alpha=0.7)

            # Wind direction
            if idx % 2 == 0:
                westward = is_prograde
                wind_name = "Easterlies" if westward else "Westerlies"
            else:
                westward = not is_prograde
                wind_name = "Westerlies" if not westward else "Easterlies"

            dx = -16 if westward else 16
            x_start = 42 if westward else 26
            ax.annotate(
                "",
                xy=(x_start + dx, lat_mid),
                xytext=(x_start, lat_mid),
                arrowprops=dict(arrowstyle="->", color="#0f172a", lw=2.0),
            )
            ax.text(
                34,
                lat_mid + (2.5 if hemi > 0 else -3.5),
                f"Cell {idx+1}: {wind_name}",
                ha="center",
                va="center",
                fontsize=7.5,
                color="#0f172a",
            )

            # Gyre rotation label in ocean column
            nh_cw = (idx % 2 == 0) if is_prograde else (idx % 2 == 1)
            gyre_cw = nh_cw if hemi > 0 else (not nh_cw)
            gyre_txt = "CW Gyre" if gyre_cw else "CCW Gyre"
            ax.text(
                64,
                lat_mid,
                gyre_txt,
                ha="center",
                va="center",
                fontsize=8,
                color="#1d4ed8" if not gyre_cw else "#b91c1c",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#94a3b8", alpha=0.85),
            )

    ax.axhline(0, color="#dc2626", linewidth=1.6, label="Equator / ITCZ Baseline")

    # Pressure zone labels on left axis
    ax.text(2, 0, "LOW (ITCZ - Wet)", va="center", ha="left", fontsize=8, fontweight="bold", color="#b91c1c")
    for idx in range(1, cells + 1):
        lat = idx * cell_width
        is_high = (idx % 2 == 1)
        lbl = "HIGH (Dry)" if is_high else "LOW (Wet)"
        col = "#92400e" if is_high else "#0369a1"
        if lat < 89:
            ax.text(2, lat, lbl, va="center", ha="left", fontsize=7.5, fontweight="bold", color=col)
            ax.text(2, -lat, lbl, va="center", ha="left", fontsize=7.5, fontweight="bold", color=col)

    ax.set_yticks([-90, -60, -30, 0, 30, 60, 90])
    ax.set_yticklabels(["90°S", "60°S", "30°S", "0°", "30°N", "60°N", "90°N"])
    ax.set_xticks([])
    ax.set_title(
        f"Planetary Circulation, Ocean Gyres & Climate Bands ({spin.capitalize()} Spin, {cells} Cells/Hemisphere)",
        fontsize=12,
        fontweight="bold",
        pad=12,
        color="#0f172a",
    )
    ax.set_ylabel("Latitude")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close(fig)
    print(f"Saved diagram to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render planetary circulation & gyre diagram PNG")
    parser.add_argument("--spin", choices=["prograde", "retrograde"], default="prograde")
    parser.add_argument("--cells", type=int, choices=[1, 3, 5, 7], default=3)
    parser.add_argument("--output", default="planetary_circulation.png")
    args = parser.parse_args()
    render_diagram(args.spin, args.cells, Path(args.output))


if __name__ == "__main__":
    main()
