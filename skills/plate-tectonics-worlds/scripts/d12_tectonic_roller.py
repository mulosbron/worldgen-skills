#!/usr/bin/env python3
"""
d12_tectonic_roller.py
Drafts tectonic plate motion (D12 clock or D8 compass), crust types, hotspots, and
ancient tectonics (paleo-orogeny) for tabletop RPGs and quick worldbuilding.
"""

import argparse
import json
import math
import random
import sys

CLOCK_DIRECTIONS = {
    12: ("North (N)", 0),
    1: ("North-Northeast (NNE)", 30),
    2: ("East-Northeast (ENE)", 60),
    3: ("East (E)", 90),
    4: ("East-Southeast (ESE)", 120),
    5: ("South-Southeast (SSE)", 150),
    6: ("South (S)", 180),
    7: ("South-Southwest (SSW)", 210),
    8: ("West-Southwest (WSW)", 240),
    9: ("West (W)", 270),
    10: ("West-Northwest (WNW)", 300),
    11: ("North-Northwest (NNW)", 330),
}

D8_DIRECTIONS = {
    1: ("North (N)", 0),
    2: ("Northeast (NE)", 45),
    3: ("East (E)", 90),
    4: ("Southeast (SE)", 135),
    5: ("South (S)", 180),
    6: ("Southwest (SW)", 225),
    7: ("West (W)", 270),
    8: ("Northwest (NW)", 315),
}


def generate_tectonic_roll(
    num_plates: int,
    water_ratio: float,
    dice: str,
    quadrosphere: bool,
    seed: int | None
) -> dict:
    rng = random.Random(seed)
    continental_count = max(1, round(num_plates * (1.0 - water_ratio)))
    oceanic_count = max(1, num_plates - continental_count)

    crusts = ["continental"] * continental_count + ["oceanic"] * oceanic_count
    rng.shuffle(crusts)

    plates = []
    for idx in range(1, num_plates + 1):
        if dice == "d12":
            roll = rng.randint(1, 12)
            dir_name, azimuth = CLOCK_DIRECTIONS[roll]
        else:
            roll = rng.randint(1, 8)
            dir_name, azimuth = D8_DIRECTIONS[roll]

        rad = math.radians(azimuth)
        spin = rng.choice(["slight clockwise rotation", "slight counterclockwise rotation", "linear translation"])
        size_tier = "Major" if idx <= max(3, num_plates // 3) else "Minor"

        plates.append({
            "plate_id": f"P{idx:02d}",
            "size_tier": size_tier,
            "crust": crusts[idx - 1],
            "dice_roll": f"{dice.upper()}={roll}",
            "direction": dir_name,
            "azimuth_deg": azimuth,
            "unit_vector_xy": [round(math.sin(rad), 3), round(math.cos(rad), 3)],
            "rotational_note": spin
        })

    # Hotspots and ancient tectonics
    hotspot_count = max(2, num_plates // 4)
    hotspots = []
    for h in range(1, hotspot_count + 1):
        host = rng.choice(plates)
        feature = (
            "Volcanic island chain + eroded atolls (Hawaii type)"
            if host["crust"] == "oceanic"
            else "Giant continental super-caldera (Yellowstone type)"
        )
        hotspots.append({
            "hotspot_id": f"HS{h}",
            "host_plate": host["plate_id"],
            "crust": host["crust"],
            "expected_feature": feature,
            "trail_opposite_azimuth_deg": (host["azimuth_deg"] + 180) % 360
        })

    paleo_ranges = [
        {
            "id": "PALEO-1",
            "host_plate": next((p["plate_id"] for p in plates if p["crust"] == "continental"), "P01"),
            "description": "Eroded interior range far from active boundaries, left by a collision hundreds of millions of years ago (Appalachian-like)."
        }
    ]

    return {
        "config": {
            "total_plates": num_plates,
            "target_water_ratio": water_ratio,
            "dice_system": dice,
            "scope": "Quadrosphere (Quarter Globe - 3/4 unexplored)" if quadrosphere else "Full Globe (2:1 Equirectangular)",
            "seed": seed
        },
        "crust_summary": {
            "continental": continental_count,
            "oceanic": oceanic_count
        },
        "plates": plates,
        "hotspots": hotspots,
        "paleo_orogeny_hooks": paleo_ranges,
        "gm_tip": "Place the main mid-ocean ridge where the two largest oceanic plates pull apart; never make an X-crossing at any node."
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="D12/D8 tectonic plate motion and hotspot generator for tabletop RPGs and quick worldbuilding."
    )
    parser.add_argument("--plates", type=int, default=12, help="Total number of plates (default: 12)")
    parser.add_argument("--water-ratio", type=float, default=0.70, help="Target ocean ratio 0.1-0.95 (Earth: 0.70)")
    parser.add_argument("--dice", choices=["d12", "d8"], default="d12", help="Motion direction die (d12 clock or d8 compass)")
    parser.add_argument("--quadrosphere", action="store_true", help="Enable quarter-globe (D&D age of exploration) scope")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    args = parser.parse_args()

    result = generate_tectonic_roll(args.plates, args.water_ratio, args.dice, args.quadrosphere, args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
