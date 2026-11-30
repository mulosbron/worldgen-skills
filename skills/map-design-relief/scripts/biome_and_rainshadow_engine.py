#!/usr/bin/env python3
"""
Biome & Rain Shadow Prediction Engine
Computes expected mean temperature (with altitude lapse rate), prevailing wind belt,
moisture index, rain shadow impact, and classifies into the 16-biome catalog.
"""

import argparse
import json


def predict_biome(latitude: float, elevation_m: float, coast_distance_km: float, mountain_side: str) -> dict:
    abs_lat = min(90.0, abs(latitude))
    hemisphere = "Northern Hemisphere (Clockwise Circulation)" if latitude >= 0 else "Southern Hemisphere (Counterclockwise Circulation)"

    # Base sea-level temperature heuristic: ~27C at equator to ~-35C at poles
    sea_level_temp = 27.0 - (abs_lat / 90.0) ** 1.35 * 62.0
    # Standard atmospheric lapse rate (~6.5 C per 1000 m)
    temp_c = round(sea_level_temp - (elevation_m / 1000.0) * 6.5, 1)

    # Prevailing wind belt
    if abs_lat < 30:
        wind_belt = "Trade Winds (Toward the Equator, East to West)"
    elif abs_lat < 60:
        wind_belt = "Westerlies (West to East)"
    else:
        wind_belt = "Polar Easterlies (Outward from the Poles)"

    # Base moisture index (0.0 = hyper-arid, 1.0 = rainforest)
    # Wet near equator (0-15) and mid-latitudes (45-60), dry near 30th parallel belt
    if abs_lat <= 15:
        moisture = 0.85
    elif abs_lat <= 35:
        moisture = 0.25 + 0.15 * (1.0 - abs(abs_lat - 28.0) / 15.0)
        moisture = max(0.15, min(0.45, 0.25))
    elif abs_lat <= 60:
        moisture = 0.65
    else:
        moisture = 0.25

    # Continentality (inland drying)
    inland_penalty = min(0.35, (coast_distance_km / 2000.0) * 0.35)
    moisture -= inland_penalty

    # Rain shadow modifier
    if mountain_side == "windward":
        moisture += 0.25
        rain_shadow_note = "Windward slope: moist air rises, producing heavy rain and large rivers."
    elif mountain_side == "leeward":
        moisture -= 0.35
        rain_shadow_note = "Rain shadow (leeward): the mountain barrier trapped the moisture; dry descending air creates aridity."
    else:
        rain_shadow_note = "No direct mountain barrier."

    moisture = round(max(0.05, min(1.0, moisture)), 2)

    # 16-Biome classification
    if elevation_m >= 3200 and temp_c < 6:
        biome = "Alpine Tundra"
    elif elevation_m >= 1600 and moisture >= 0.45 and temp_c >= -2:
        biome = "Montane Forest"
    elif temp_c <= -12:
        biome = "Polar Desert"
    elif temp_c <= 0:
        biome = "Tundra" if moisture < 0.35 else "Taiga / Boreal Forest"
    elif abs_lat >= 45 and moisture >= 0.40:
        biome = "Taiga / Boreal Forest"
    elif temp_c >= 21:
        if moisture >= 0.75:
            biome = "Tropical Rainforest"
        elif moisture >= 0.60:
            biome = "Subtropical Rainforest"
        elif moisture >= 0.45:
            biome = "Subtropical & Tropical Dry Forest"
        elif moisture >= 0.30:
            biome = "Savanna"
        elif moisture >= 0.18:
            biome = "Xeric Shrubland"
        else:
            biome = "Arid Desert"
    else:
        if moisture >= 0.55:
            biome = "Temperate Broadleaf Forest"
        elif moisture >= 0.40 and 30 <= abs_lat <= 44 and coast_distance_km < 300:
            biome = "Mediterranean Mosaic"
        elif moisture >= 0.32:
            biome = "Temperate Steppe" if coast_distance_km > 250 else "Semi-Arid Shrubland"
        elif moisture >= 0.18:
            biome = "Dry / Cold Steppe"
        else:
            biome = "Arid Desert"

    # Climate zone label
    if abs_lat < 23.5:
        climate_zone = "Tropical"
    elif abs_lat < 35:
        climate_zone = "Subtropical"
    elif abs_lat < 60:
        climate_zone = "Temperate"
    else:
        climate_zone = "Polar"

    return {
        "inputs": {
            "latitude": latitude,
            "elevation_m": elevation_m,
            "coast_distance_km": coast_distance_km,
            "mountain_side": mountain_side,
        },
        "hemisphere": hemisphere,
        "climate_zone": climate_zone,
        "wind_belt": wind_belt,
        "estimated_mean_temp_c": temp_c,
        "moisture_index": moisture,
        "rain_shadow_note": rain_shadow_note,
        "predicted_biome": biome,
        "diffusion_note": "Crops, animals, and technology spread much faster East-West along the same latitude than North-South."
    }


def main():
    parser = argparse.ArgumentParser(description="Biome prediction engine based on latitude, elevation, and rain shadow.")
    parser.add_argument("--latitude", type=float, required=True, help="Latitude (-90..90)")
    parser.add_argument("--elevation", type=float, default=200.0, help="Elevation (meters)")
    parser.add_argument("--coast-distance", type=float, default=150.0, help="Distance to coast (km)")
    parser.add_argument("--mountain-side", choices=["none", "windward", "leeward"], default="none")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = predict_biome(args.latitude, args.elevation, args.coast_distance, args.mountain_side)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Predicted Biome : {res['predicted_biome']}")
        print(f"Climate Zone    : {res['climate_zone']} | {res['hemisphere']}")
        print(f"Prevailing Wind : {res['wind_belt']}")
        print(f"Mean Temp.      : {res['estimated_mean_temp_c']} C | Moisture Index: {res['moisture_index']}")
        print(f"Rain Shadow     : {res['rain_shadow_note']}")
        print(f"Diffusion Rule  : {res['diffusion_note']}")


if __name__ == "__main__":
    main()
