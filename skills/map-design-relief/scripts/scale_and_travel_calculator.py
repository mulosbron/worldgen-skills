#!/usr/bin/env python3
"""
Map Scale & Travel Pacing Calculator
Calculates total map dimensions, area, real-world benchmarks, hex/grid guidelines,
and travel times for foot, horse, wagon, and sailing ship.
"""

import argparse
import json

BENCHMARKS_SQ_MI = {
    "Marmara Region": 26000,
    "Alabama (USA)": 52420,
    "England": 50301,
    "Turkey": 302535,
    "France": 213011,
    "Texas": 268596,
}

TRAVEL_SPEEDS_MPH_DAILY_MILES = {
    "foot_normal": {"label": "On Foot (Normal Pace)", "miles_per_day": 24},
    "foot_rough_terrain": {"label": "On Foot (Mountain/Forest/Rough Terrain)", "miles_per_day": 12},
    "mounted_traveler": {"label": "Mounted Traveler", "miles_per_day": 40},
    "caravan_wagon": {"label": "Cargo Wagon / Caravan", "miles_per_day": 18},
    "sailing_ship": {"label": "Sailing Ship (Fair Wind)", "miles_per_day": 72},
}


def compute_scale(width: float, height: float, miles_per_unit: float, distance: float | None, scale_type: str) -> dict:
    w_mi = width * miles_per_unit
    h_mi = height * miles_per_unit
    area_sq_mi = w_mi * h_mi
    area_sq_km = area_sq_mi * 2.58999

    closest_bench = min(BENCHMARKS_SQ_MI.items(), key=lambda kv: abs(kv[1] - area_sq_mi))
    ratio = area_sq_mi / closest_bench[1]

    warnings = []
    if scale_type == "regional" and not (6 <= miles_per_unit <= 24):
        warnings.append(f"The recommended hex/square size for regional maps is 6-24 miles (given: {miles_per_unit}).")
    if scale_type == "world" and w_mi < 1000:
        warnings.append("Total width is under 1000 miles for a world-scale map; regional scale may fit better.")
    if w_mi > 10000:
        warnings.append("On maps over 10,000 miles, watch for cultural uniformity and empty space.")

    travel = {}
    if distance is not None and distance > 0:
        for key, info in TRAVEL_SPEEDS_MPH_DAILY_MILES.items():
            days = distance / info["miles_per_day"]
            travel[key] = {
                "mode": info["label"],
                "days": round(days, 1),
                "weeks": round(days / 7.0, 2),
            }

    return {
        "scale_type": scale_type,
        "dimensions_miles": {"width": round(w_mi, 1), "height": round(h_mi, 1)},
        "dimensions_km": {"width": round(w_mi * 1.60934, 1), "height": round(h_mi * 1.60934, 1)},
        "area_sq_miles": round(area_sq_mi, 1),
        "area_sq_km": round(area_sq_km, 1),
        "real_world_comparison": f"About {ratio:.2f}x the size of {closest_bench[0]}",
        "travel_estimates_for_miles": distance,
        "travel": travel,
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="Map scale and travel time calculator.")
    parser.add_argument("--width", type=float, required=True, help="Map width (units/squares)")
    parser.add_argument("--height", type=float, required=True, help="Map height (units/squares)")
    parser.add_argument("--miles-per-unit", type=float, required=True, help="Miles per unit")
    parser.add_argument("--distance", type=float, default=None, help="Distance between two points (miles)")
    parser.add_argument("--scale-type", choices=["world", "regional", "battle"], default="regional")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    args = parser.parse_args()

    res = compute_scale(args.width, args.height, args.miles_per_unit, args.distance, args.scale_type)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Scale Type : {res['scale_type']}")
        print(f"Size       : {res['dimensions_miles']['width']} x {res['dimensions_miles']['height']} mi "
              f"({res['dimensions_km']['width']} x {res['dimensions_km']['height']} km)")
        print(f"Total Area : {res['area_sq_miles']:,.1f} mi^2 ({res['area_sq_km']:,.1f} km^2)")
        print(f"Comparison : {res['real_world_comparison']}")
        if res["travel"]:
            print(f"\nEstimated travel times for {args.distance} mi ({args.distance*1.60934:.1f} km):")
            for v in res["travel"].values():
                print(f"  - {v['mode']}: {v['days']} days ({v['weeks']} weeks)")
        if res["warnings"]:
            print("\nWarnings:")
            for w in res["warnings"]:
                print(f"  ! {w}")


if __name__ == "__main__":
    main()
