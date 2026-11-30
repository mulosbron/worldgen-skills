#!/usr/bin/env python3
"""
map_grid_overlay.py
Generates a 2:1, 12x6 (30° lat/lon) equirectangular map grid template (PNG)
for Photoshop, Krita, GPlates, and G.Projector workflows.
"""

import argparse
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def generate_grid_png(width: int, height: int, output_path: str, quadrosphere: bool = False) -> None:
    dpi = 100
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi)
    ax = fig.add_axes([0.05, 0.08, 0.90, 0.82])

    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.set_facecolor("#F7F9FC")

    # Polar distortion warning bands (60-90 degrees)
    ax.axhspan(60, 90, color="#DCE8F8", alpha=0.55, label="Polar Distortion Zone (60°-90°)")
    ax.axhspan(-90, -60, color="#DCE8F8", alpha=0.55)

    # Subtropical desert/high-pressure line (30 degrees)
    ax.axhline(30, color="#D97706", linestyle="--", linewidth=1.2, alpha=0.75)
    ax.axhline(-30, color="#D97706", linestyle="--", linewidth=1.2, alpha=0.75)

    # Equator (ITCZ)
    ax.axhline(0, color="#DC2626", linestyle="-", linewidth=1.6, alpha=0.85, label="Equator (0° - ITCZ)")

    # 12x6 (30 degree) grid
    lon_ticks = list(range(-180, 181, 30))
    lat_ticks = list(range(-90, 91, 30))
    ax.set_xticks(lon_ticks)
    ax.set_yticks(lat_ticks)
    ax.grid(True, which="major", color="#334155", linewidth=0.9, alpha=0.65)

    # Left-right wrap markers
    ax.text(-178, 0, "  <-- WRAP EDGE (180°W = 180°E)", color="#0F172A", fontsize=9, va="bottom", fontweight="bold")
    ax.text(178, 0, "WRAP EDGE (180°E = 180°W) -->  ", color="#0F172A", fontsize=9, va="bottom", ha="right", fontweight="bold")

    # Wind belt labels (inner right edge)
    wind_labels = [
        (75, "Polar Easterlies (E->W)"),
        (45, "Westerlies (W->E)"),
        (15, "Trades (E->W)"),
        (-15, "Trades (E->W)"),
        (-45, "Westerlies (W->E)"),
        (-75, "Polar Easterlies (E->W)")
    ]
    for lat, txt in wind_labels:
        ax.text(176, lat, txt, fontsize=8.5, ha="right", va="center", color="#1E3A8A",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#93C5FD", alpha=0.85))

    if quadrosphere:
        rect = patches.Rectangle((-90, 0), 180, 90, linewidth=2.5, edgecolor="#059669", facecolor="#10B981", alpha=0.14)
        ax.add_patch(rect)
        ax.text(0, 45, "QUADROSPHERE\n(Active Campaign Quarter Globe)", color="#065F46",
                fontsize=12, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#059669", alpha=0.9))

    ax.set_xlabel("Longitude (12 Columns x 30° = 360°)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Latitude (6 Rows x 30° = 180°)", fontsize=10, fontweight="bold")
    ax.set_title("2:1 Equirectangular 12x6 Tectonic Map Template (Globe / GPlates Compatible)", fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="lower left", fontsize=8.5, framealpha=0.92)

    fig.savefig(output_path, dpi=dpi)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generates a 2:1 equirectangular 12x6 (30°) tectonic map grid PNG template."
    )
    parser.add_argument("--width", type=int, default=1600, help="Image width (px, 2:1 ratio recommended)")
    parser.add_argument("--height", type=int, default=800, help="Image height (px)")
    parser.add_argument("--quadrosphere", action="store_true", help="Highlight the quarter-globe (Quadrosphere) work area")
    parser.add_argument("--output", required=True, help="Output PNG path")
    args = parser.parse_args()

    generate_grid_png(args.width, args.height, args.output, args.quadrosphere)
    print(f"Grid template created: {args.output} ({args.width}x{args.height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
