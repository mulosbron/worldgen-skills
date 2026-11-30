#!/usr/bin/env python3
"""
wind_and_gyre_calculator.py
Calculates wind belts (30° bands) and ocean gyres from the planet's
rotation direction (prograde/retrograde) and spin multiplier.
"""

import argparse
import json
import sys


def compute_winds_and_gyres(rotation: str, spin_multiplier: float) -> dict:
    prograde = (rotation == "prograde")
    e_to_w = "East -> West" if prograde else "West -> East"
    w_to_e = "West -> East" if prograde else "East -> West"

    if spin_multiplier < 0.5:
        regime = "Slow Rotation (<0.5x Earth): one large circulation cell; belts beyond 30° disappear."
        wind_zones = [
            {
                "latitude_band": "0° (ITCZ)",
                "name": "Equatorial Convergence Zone (Doldrums)",
                "pressure": "Low Pressure",
                "direction": "Weak / Variable",
                "climate_effect": "Hot, humid, constant rain"
            },
            {
                "latitude_band": "0° - 90° (N & S)",
                "name": "Expanded Tropical Belt",
                "pressure": "Wide Hadley Cell",
                "direction": e_to_w,
                "climate_effect": "Single dominant circulation from equator to pole; mid-latitude westerlies vanish"
            }
        ]
        gyres = [
            {
                "band": "0° - 90°",
                "equatorial_flow": f"{e_to_w} (Neutral)",
                "poleward_coastal_flow": "Warm Current",
                "return_coastal_flow": "Cold Current",
                "note": "Slow rotation produces one giant ocean gyre."
            }
        ]
    elif spin_multiplier > 2.0:
        regime = "Fast Rotation (>2.0x Earth): wind belts double in each hemisphere (to 6 cells)."
        step = 15
        wind_zones = [
            {
                "latitude_band": "0° (ITCZ)",
                "name": "Narrow Equatorial Belt",
                "pressure": "Low Pressure",
                "direction": "Weak / Variable",
                "climate_effect": "Narrow, intense tropical rain belt"
            }
        ]
        for idx, lat_start in enumerate(range(0, 90, step)):
            lat_end = lat_start + step
            direction = e_to_w if idx % 2 == 0 else w_to_e
            boundary_note = "High pressure (arid/desert)" if idx % 2 == 0 else "Low pressure (stormy/rainy)"
            wind_zones.append({
                "latitude_band": f"{lat_start}° - {lat_end}° (N & S)",
                "name": f"Fast Rotation Cell #{idx + 1}",
                "pressure": boundary_note,
                "direction": direction,
                "climate_effect": "Narrow, rapidly alternating wet and dry biome bands"
            })
        gyres = [
            {
                "band": "0° - 22.5°",
                "equatorial_flow": f"{e_to_w} (Neutral)",
                "poleward_coastal_flow": "Warm Current",
                "return_coastal_flow": "Cold Current"
            },
            {
                "band": "22.5° - 45°",
                "rotation_rule": "Rotates opposite to the band below",
                "poleward_coastal_flow": "Warm Current",
                "return_coastal_flow": "Cold Current"
            },
            {
                "band": "45° - 75°",
                "rotation_rule": "Rotates opposite to the band below",
                "poleward_coastal_flow": "Warm Current",
                "return_coastal_flow": "Cold Current"
            }
        ]
    else:
        regime = "Earth-Like Rotation (0.5x - 2.0x): standard 6 main wind belts at 30° intervals."
        wind_zones = [
            {
                "latitude_band": "0°",
                "name": "ITCZ / Doldrums",
                "pressure": "Low Pressure",
                "direction": "Very weak / Calm",
                "climate_effect": "Hot, very humid, equatorial rainforests"
            },
            {
                "latitude_band": "0° - 30° (N & S)",
                "name": "Tropical Easterlies (Trades)" if prograde else "Tropical Westerlies (Retrograde)",
                "pressure": "Transition",
                "direction": e_to_w,
                "climate_effect": "Tropical storm and hurricane corridor"
            },
            {
                "latitude_band": "30° (N & S)",
                "name": "Subtropical Ridges (Horse Latitudes)",
                "pressure": "High Pressure",
                "direction": "Light / Indeterminate",
                "climate_effect": "Sinking dry air; almost no rain (major desert belt)"
            },
            {
                "latitude_band": "30° - 60° (N & S)",
                "name": "Westerlies" if prograde else "Mid-Latitude Easterlies (Retrograde)",
                "pressure": "Transition",
                "direction": w_to_e,
                "climate_effect": "Steers ocean gyres in the 40°-45° band; temperate coastal climate"
            },
            {
                "latitude_band": "60° (N & S)",
                "name": "Polar Front",
                "pressure": "Low Pressure",
                "direction": "Frontal / Stormy",
                "climate_effect": "Violent collision zone of cold polar air and mild air"
            },
            {
                "latitude_band": "60° - 90° (N & S)",
                "name": "Polar Easterlies" if prograde else "Polar Westerlies (Retrograde)",
                "pressure": "Polar High Pressure",
                "direction": e_to_w,
                "climate_effect": "Very cold and dry"
            }
        ]
        gyres = [
            {
                "band": "0° - 45° (Subtropical Gyre)",
                "equatorial_flow": f"{e_to_w} (Neutral)",
                "deflection_at_land": "Turns poleward away from the equator -> WARM CURRENT",
                "mid_latitude_turn": f"At 40°-45° the wind turns it {w_to_e} (Neutral)",
                "return_flow": "Hits the opposite continent and returns to the equator -> COLD CURRENT"
            },
            {
                "band": "45° - 75° (Subpolar Gyre)",
                "rotation_rule": "Rotates OPPOSITE to the 0°-45° gyre",
                "temperature_rule": "Branch moving away from the equator = WARM, branch returning to it = COLD"
            }
        ]

    return {
        "parameters": {
            "rotation": rotation,
            "spin_multiplier": spin_multiplier
        },
        "regime_summary": regime,
        "wind_zones": wind_zones,
        "ocean_gyres": gyres,
        "universal_rules": {
            "warm_current": "Any current flowing from equator to pole is warm.",
            "cold_current": "Any current flowing from pole to equator is cold.",
            "neutral_current": "Currents flowing latitudinally along the East-West axis are neutral.",
            "small_islands": "Small islands feel current temperature differences uniformly."
        }
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Calculates wind belts and ocean gyres from planet rotation direction and speed."
    )
    parser.add_argument("--rotation", choices=["prograde", "retrograde"], default="prograde", help="Rotation direction (prograde=Earth-like, retrograde=reversed)")
    parser.add_argument("--spin-multiplier", type=float, default=1.0, help="Multiplier of Earth's spin rate (e.g. 0.4, 1.0, 2.5)")
    parser.add_argument("--output", default=None, help="Optional JSON output path")
    args = parser.parse_args()

    result = compute_winds_and_gyres(args.rotation, args.spin_multiplier)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
