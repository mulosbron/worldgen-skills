#!/usr/bin/env python3
"""
procedural_planet_gen.py
Procedural planet generator on a 3D unit sphere in 2:1 equirectangular projection:
1. Two-stage Voronoi plates (major plates + minor plates born only on edges)
2. Multi-octave continuous 3D noise (fBm) + per-plate continental/oceanic crust
3. Tectonic boundary stress (convergent mountains, divergent ridges/rifts) and smoothing
4. Temperature from latitude, axial tilt, solar strength, and altitude + Hadley rainfall curve + rain shadow
5. Whittaker biome map and polar sea ice
6. 4-panel high-resolution PNG + JSON planet metadata output
"""

import argparse
import json
import math
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap


def box_blur_2d(arr: np.ndarray, radius: int = 2, passes: int = 2) -> np.ndarray:
    """Fast box blur with left-right longitude wrap."""
    out = arr.astype(np.float64, copy=True)
    for _ in range(passes):
        # Horizontal wrap
        acc = np.zeros_like(out)
        for dx in range(-radius, radius + 1):
            acc += np.roll(out, dx, axis=1)
        out = acc / (2 * radius + 1)
        # Vertical edge repeat (poles)
        padded = np.pad(out, ((radius, radius), (0, 0)), mode="edge")
        acc = np.zeros_like(out)
        for dy in range(0, 2 * radius + 1):
            acc += padded[dy:dy + out.shape[0], :]
        out = acc / (2 * radius + 1)
    return out


def smooth_3d_fbm(x: np.ndarray, y: np.ndarray, z: np.ndarray, rng: np.random.Generator, octaves: int = 4) -> np.ndarray:
    """Seam-free multi-octave continuous noise on a 3D unit sphere."""
    total = np.zeros_like(x, dtype=np.float64)
    amp = 1.0
    freq = 2.2
    norm = 0.0
    for _ in range(octaves):
        # 6 random 3D wave directions per octave (Perlin-like isotropic texture)
        oct_val = np.zeros_like(x, dtype=np.float64)
        for _k in range(6):
            vec = rng.normal(0.0, 1.0, size=3)
            vec /= np.linalg.norm(vec) + 1e-12
            phase = rng.uniform(0.0, 2.0 * math.pi)
            proj = (x * vec[0] + y * vec[1] + z * vec[2]) * freq + phase
            oct_val += np.sin(proj)
        total += (oct_val / 6.0) * amp
        norm += amp
        amp *= 0.5
        freq *= 2.05
    return total / norm


def fibonacci_sphere_points(n: int, rng: np.random.Generator, jitter: float = 0.25) -> np.ndarray:
    pts = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n):
        yy = 1.0 - (i / max(1, n - 1)) * 2.0
        r = math.sqrt(max(0.0, 1.0 - yy * yy))
        theta = golden * i
        xx = math.cos(theta) * r
        zz = math.sin(theta) * r
        p = np.array([xx, yy, zz], dtype=np.float64) + rng.normal(0.0, jitter, size=3)
        p /= np.linalg.norm(p) + 1e-12
        pts.append(p)
    return np.array(pts)


def generate_planet(
    width: int,
    height: int,
    major_plates: int,
    minor_plates: int,
    water_ratio: float,
    axial_tilt: float,
    solar_strength: float,
    seed: int
) -> tuple[dict, dict]:
    rng = np.random.default_rng(seed)

    # 1. 2:1 Equirectangular -> 3D Unit Sphere
    u = (np.arange(width) + 0.5) / width
    v = (np.arange(height) + 0.5) / height
    lon = (u - 0.5) * 2.0 * math.pi  # [-pi, pi]
    lat = (0.5 - v) * math.pi        # [pi/2, -pi/2]
    lon_grid, lat_grid = np.meshgrid(lon, lat)

    cos_lat = np.cos(lat_grid)
    sx = cos_lat * np.cos(lon_grid)
    sy = cos_lat * np.sin(lon_grid)
    sz = np.sin(lat_grid)
    sphere_pts = np.stack([sx, sy, sz], axis=-1)  # (H, W, 3)

    # 2. Stage-1 Voronoi: Major Plates
    major_centers = fibonacci_sphere_points(major_plates, rng, jitter=0.22)
    # Cosine similarity (max dot product = nearest center)
    dots_major = np.tensordot(sphere_pts, major_centers, axes=([2], [1]))
    major_ids = np.argmax(dots_major, axis=-1)

    # Find major plate boundaries (minor plates are born only on boundaries!)
    edge_mask = (
        (major_ids != np.roll(major_ids, 1, axis=1)) |
        (major_ids != np.roll(major_ids, -1, axis=1)) |
        (major_ids != np.roll(major_ids, 1, axis=0)) |
        (major_ids != np.roll(major_ids, -1, axis=0))
    )
    edge_ys, edge_xs = np.where(edge_mask)

    minor_centers = []
    if minor_plates > 0 and len(edge_ys) > 0:
        order = rng.permutation(len(edge_ys))
        min_dot = math.cos(math.radians(18.0))
        for idx in order:
            cand = sphere_pts[edge_ys[idx], edge_xs[idx]]
            if all(np.dot(cand, c) < min_dot for c in minor_centers):
                minor_centers.append(cand)
                if len(minor_centers) >= minor_plates:
                    break

    all_centers = np.vstack([major_centers, minor_centers]) if minor_centers else major_centers
    total_plates = len(all_centers)

    # Stage-2 Voronoi: All Plates
    dots_all = np.tensordot(sphere_pts, all_centers, axes=([2], [1]))
    plate_ids = np.argmax(dots_all, axis=-1)

    # 3. Crust Type (some large plates are oceanic; follows target water ratio)
    plate_areas = np.bincount(plate_ids.ravel(), minlength=total_plates)
    # Sort areas; assign oceanic/continental to hit the target water ratio
    crust_is_continental = np.zeros(total_plates, dtype=bool)
    target_land_area = (1.0 - water_ratio) * width * height
    # Prefer keeping the 2 largest plates oceanic (Pacific rule)
    sorted_idx = np.argsort(-plate_areas)
    perm = list(sorted_idx[2:]) + list(sorted_idx[:2])
    acc_area = 0
    for pid in perm:
        if acc_area < target_land_area:
            crust_is_continental[pid] = True
            acc_area += plate_areas[pid]

    # Plate base height + smoothing (continental shelf)
    base_elev = np.where(crust_is_continental[plate_ids], 0.24, -0.26)
    base_elev = box_blur_2d(base_elev, radius=max(2, width // 120), passes=3)

    # Multi-octave 3D fBm continent noise
    fbm_continent = smooth_3d_fbm(sx, sy, sz, rng, octaves=5)
    fbm_detail = smooth_3d_fbm(sx * 2.1, sy * 2.1, sz * 2.1, rng, octaves=4)

    # 4. Tectonic Boundary Stress (rotation axis omega_i -> tangential velocity v = omega x p)
    omegas = rng.normal(0.0, 1.0, size=(total_plates, 3))
    omegas /= (np.linalg.norm(omegas, axis=1, keepdims=True) + 1e-12)

    vel = np.cross(omegas[plate_ids], sphere_pts)  # (H, W, 3)

    stress = np.zeros((height, width), dtype=np.float64)
    for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        nb_ids = np.roll(np.roll(plate_ids, dy, axis=0), dx, axis=1)
        diff_mask = (plate_ids != nb_ids)
        nb_pts = np.roll(np.roll(sphere_pts, dy, axis=0), dx, axis=1)
        nb_vel = np.roll(np.roll(vel, dy, axis=0), dx, axis=1)

        normal = nb_pts - sphere_pts
        norm_len = np.linalg.norm(normal, axis=-1, keepdims=True) + 1e-12
        normal /= norm_len

        conv = np.sum((vel - nb_vel) * normal, axis=-1)
        # Continental-continental collision builds extra-high mountains
        both_cont = crust_is_continental[plate_ids] & crust_is_continental[nb_ids]
        boost = np.where(both_cont & (conv > 0), 1.65, 1.0)
        stress += np.where(diff_mask, conv * boost, 0.0)

    stress_smooth = box_blur_2d(stress, radius=max(3, width // 90), passes=4)
    stress_max = np.max(np.abs(stress_smooth)) + 1e-9
    stress_norm = stress_smooth / stress_max

    # Final elevation and sea level fitted to the target water ratio
    elevation_raw = base_elev + 0.42 * fbm_continent + 0.14 * fbm_detail + 0.34 * np.maximum(0.0, stress_norm) + 0.12 * np.minimum(0.0, stress_norm)
    sea_level = float(np.quantile(elevation_raw, water_ratio))
    elevation = elevation_raw - sea_level  # >0 land, <=0 ocean

    # 5. Climate Simulation: Temperature and Precipitation
    abs_lat = np.abs(lat_grid)
    tilt_factor = 1.0 - 0.12 * abs(axial_tilt - 23.5) / 23.5
    temp_noise = smooth_3d_fbm(sx * 1.4, sy * 1.4, sz * 1.4, rng, octaves=3)
    altitude_drop = 0.72 * np.maximum(0.0, elevation)
    temperature = solar_strength * tilt_factor * (np.cos(abs_lat) ** 1.15) - altitude_drop + 0.08 * temp_noise
    temperature = np.clip(temperature, -0.2, 1.15)

    # Hadley + Subtropical Desert Dip + Mid-Latitude Rain Band
    precip_base = (
        0.88 * np.exp(-((abs_lat) / 0.34) ** 2)
        + 0.56 * np.exp(-((abs_lat - 0.96) / 0.36) ** 2)
        + 0.18
        - 0.48 * np.exp(-((abs_lat - 0.50) / 0.19) ** 2)
    )
    precip_noise = smooth_3d_fbm(sx * 1.7 + 3.1, sy * 1.7, sz * 1.7, rng, octaves=3)

    # Simple rain shadow (high mountain block upwind)
    mountain_block = np.maximum(0.0, elevation - 0.20)
    trade_mask = abs_lat < math.radians(30.0)
    # Trades blow east to west (a mountain at dx=+1 dries the west); westerlies blow west to east
    shadow_east = box_blur_2d(np.roll(mountain_block, -max(3, width // 45), axis=1), radius=max(2, width // 90), passes=2)
    shadow_west = box_blur_2d(np.roll(mountain_block, max(3, width // 45), axis=1), radius=max(2, width // 90), passes=2)
    rain_shadow = np.where(trade_mask, shadow_east, shadow_west)

    precipitation = np.clip(precip_base + 0.16 * precip_noise - 1.15 * rain_shadow, 0.0, 1.0)

    # 6. Whittaker Biome Assignment + Polar Sea Ice
    # 0: Deep Ocean, 1: Continental Shelf, 2: Polar Ice, 3: Tundra, 4: Taiga,
    # 5: Steppe/Grassland, 6: Temperate Forest, 7: Desert, 8: Savanna, 9: Tropical Rainforest, 10: High Mountain/Snow
    biome = np.zeros((height, width), dtype=np.int32)
    is_land = elevation > 0.0
    is_shelf = (~is_land) & (elevation > -0.10)
    is_sea_ice = (~is_land) & (temperature < 0.06)

    biome[~is_land] = 0
    biome[is_shelf] = 1
    biome[is_sea_ice] = 2

    # Land biome prototypes: (temp, precip) -> biome_id
    prototypes = [
        (0.02, 0.20, 2),  # Glacier
        (0.16, 0.25, 3),  # Tundra
        (0.32, 0.52, 4),  # Taiga
        (0.50, 0.30, 5),  # Steppe
        (0.55, 0.68, 6),  # Temperate Forest
        (0.82, 0.14, 7),  # Desert
        (0.82, 0.45, 8),  # Savanna
        (0.88, 0.82, 9),  # Tropical Rainforest
    ]
    land_t = temperature[is_land]
    land_p = precipitation[is_land]
    best_dist = np.full(land_t.shape, 1e9)
    best_id = np.full(land_t.shape, 5, dtype=np.int32)
    for pt, pp, bid in prototypes:
        d = (land_t - pt) ** 2 + (land_p - pp) ** 2
        better = d < best_dist
        best_dist[better] = d[better]
        best_id[better] = bid

    biome[is_land] = best_id
    biome[is_land & (elevation > 0.38)] = 10  # High mountain peaks

    arrays = {
        "plate_ids": plate_ids,
        "elevation": elevation,
        "stress": stress_norm,
        "temperature": temperature,
        "precipitation": precipitation,
        "biome": biome,
        "all_centers": all_centers,
        "crust_is_continental": crust_is_continental
    }
    meta = {
        "seed": seed,
        "resolution": [width, height],
        "major_plates": major_plates,
        "minor_plates_spawned": len(minor_centers),
        "total_plates": total_plates,
        "continental_plates": int(np.sum(crust_is_continental)),
        "oceanic_plates": int(total_plates - np.sum(crust_is_continental)),
        "actual_ocean_ratio": round(float(np.mean(~is_land)), 4),
        "sea_ice_ratio": round(float(np.mean(is_sea_ice)), 4),
        "axial_tilt_deg": axial_tilt,
        "solar_strength": solar_strength,
        "biome_percentages": {
            "Deep Ocean": round(float(np.mean(biome == 0) * 100), 2),
            "Continental Shelf": round(float(np.mean(biome == 1) * 100), 2),
            "Polar Ice": round(float(np.mean(biome == 2) * 100), 2),
            "Tundra": round(float(np.mean(biome == 3) * 100), 2),
            "Taiga": round(float(np.mean(biome == 4) * 100), 2),
            "Steppe": round(float(np.mean(biome == 5) * 100), 2),
            "Temperate Forest": round(float(np.mean(biome == 6) * 100), 2),
            "Desert": round(float(np.mean(biome == 7) * 100), 2),
            "Savanna": round(float(np.mean(biome == 8) * 100), 2),
            "Tropical Rainforest": round(float(np.mean(biome == 9) * 100), 2),
            "High Mountain Peak": round(float(np.mean(biome == 10) * 100), 2)
        }
    }
    return arrays, meta


def render_planet_sheet(arrays: dict, meta: dict, output_png: str) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.2), dpi=130)
    fig.patch.set_facecolor("#0F172A")

    extent = [-180, 180, -90, 90]

    # Panel 1: Tectonic Plates & Stress
    ax = axes[0, 0]
    ax.imshow(arrays["plate_ids"], extent=extent, cmap="tab20", interpolation="nearest", aspect="auto")
    # Convergent mountain stress contour
    ax.contour(
        np.linspace(-180, 180, arrays["stress"].shape[1]),
        np.linspace(90, -90, arrays["stress"].shape[0]),
        arrays["stress"],
        levels=[0.35],
        colors=["#FACC15"],
        linewidths=1.0
    )
    ax.set_title(f"1. Tectonic Plates ({meta['total_plates']} Plates; Yellow = Convergent Stress)", color="white", fontsize=11, fontweight="bold")

    # Panel 2: Elevation & Continental Shelf
    ax = axes[0, 1]
    ax.imshow(arrays["elevation"], extent=extent, cmap="terrain", vmin=-0.55, vmax=0.55, aspect="auto")
    ax.contour(
        np.linspace(-180, 180, arrays["elevation"].shape[1]),
        np.linspace(90, -90, arrays["elevation"].shape[0]),
        arrays["elevation"],
        levels=[0.0],
        colors=["#0F172A"],
        linewidths=0.6
    )
    ax.set_title(f"2. Elevation & Coastlines (Ocean: {meta['actual_ocean_ratio']*100:.1f}%)", color="white", fontsize=11, fontweight="bold")

    # Panel 3: Biomes & Polar Ice
    ax = axes[1, 0]
    biome_colors = [
        "#0C2D48",  # 0 Deep Ocean
        "#1D6FA5",  # 1 Continental Shelf
        "#E2E8F0",  # 2 Polar Ice
        "#94A3B8",  # 3 Tundra
        "#2D5A27",  # 4 Taiga
        "#A3B18A",  # 5 Steppe
        "#3A7D44",  # 6 Temperate Forest
        "#E9C46A",  # 7 Desert
        "#C9A227",  # 8 Savanna
        "#14532D",  # 9 Tropical Rainforest
        "#CBD5E1",  # 10 High Mountain
    ]
    ax.imshow(arrays["biome"], extent=extent, cmap=ListedColormap(biome_colors), vmin=0, vmax=10, interpolation="nearest", aspect="auto")
    ax.set_title("3. Climate, Biomes & Rain Shadow", color="white", fontsize=11, fontweight="bold")

    # Panel 4: Wind Belts & Temperature
    ax = axes[1, 1]
    ax.imshow(arrays["temperature"], extent=extent, cmap="inferno", vmin=-0.1, vmax=1.05, aspect="auto")
    for lat_line in [-60, -30, 0, 30, 60]:
        ax.axhline(lat_line, color="white", linestyle="--", linewidth=0.8, alpha=0.7)
    for lat_pos, arrow in [(75, "<<< Polar Easterlies"), (45, ">>> Westerlies"), (15, "<<< Trades"), (-15, "<<< Trades"), (-45, ">>> Westerlies"), (-75, "<<< Polar Easterlies")]:
        ax.text(0, lat_pos, arrow, color="white", fontsize=8.5, ha="center", va="center", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", fc="#0F172A", ec="none", alpha=0.65))
    ax.set_title(f"4. Temperature & 30° Wind Belts (Axial Tilt: {meta['axial_tilt_deg']}°)", color="white", fontsize=11, fontweight="bold")

    for row in axes:
        for a in row:
            a.set_xticks([-180, -90, 0, 90, 180])
            a.set_yticks([-90, -60, -30, 0, 30, 60, 90])
            a.tick_params(colors="#CBD5E1", labelsize=8)
            for spine in a.spines.values():
                spine.set_edgecolor("#475569")

    fig.suptitle(f"Procedural Planet Simulation (Seed={meta['seed']})", color="#F8FAFC", fontsize=14, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(output_png, dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generates a 2:1 planet map with Voronoi tectonic plates, fBm continents, stress mountains, and Whittaker biomes."
    )
    parser.add_argument("--width", type=int, default=640, help="Map width (default: 640)")
    parser.add_argument("--height", type=int, default=320, help="Map height (default: 320)")
    parser.add_argument("--major-plates", type=int, default=8, help="Number of major plates (Earth: 7-8)")
    parser.add_argument("--minor-plates", type=int, default=10, help="Number of minor plates born on edges")
    parser.add_argument("--water-ratio", type=float, default=0.70, help="Target ocean ratio (0.3 - 0.9)")
    parser.add_argument("--axial-tilt", type=float, default=23.5, help="Planet axial tilt (degrees)")
    parser.add_argument("--solar-strength", type=float, default=1.0, help="Solar strength multiplier (0.7 cold - 1.3 hot)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--meta-output", default=None, help="Optional JSON metadata output path")
    args = parser.parse_args()

    arrays, meta = generate_planet(
        args.width, args.height, args.major_plates, args.minor_plates,
        args.water_ratio, args.axial_tilt, args.solar_strength, args.seed
    )
    render_planet_sheet(arrays, meta, args.output)
    if args.meta_output:
        with open(args.meta_output, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
