#!/usr/bin/env python3
"""
plate_boundary_classifier.py
Classifies plate boundary subtypes
and returns expected landforms, earthquake/volcano risk, and real-world examples.
"""

import argparse
import json
import sys

BOUNDARY_DB = {
    ("convergent", "oceanic", "continental"): {
        "subtype": "Oceanic - Continental Convergent (Subduction)",
        "mechanism": "Dense, thin mafic oceanic crust subducts beneath thick, light felsic continental crust.",
        "landforms": [
            "Deep ocean trench (sea side)",
            "Coastal mountain range (land side)",
            "Active volcanic arc"
        ],
        "earthquakes": "Very strong and frequent (shallow to deep)",
        "volcanism": "High (explosive continental arc volcanoes)",
        "real_world_examples": ["Andes (West Coast of South America)", "US Washington-Oregon (Cascadia)"]
    },
    ("convergent", "oceanic", "oceanic"): {
        "subtype": "Oceanic - Oceanic Convergent (Island Arc)",
        "mechanism": "The older, colder, denser oceanic plate subducts beneath the other oceanic plate.",
        "landforms": [
            "Deep ocean trench",
            "Seamounts",
            "Volcanic island arc"
        ],
        "earthquakes": "Very strong",
        "volcanism": "High (volcanic island chains)",
        "real_world_examples": ["Philippines", "Japan", "Indonesia (Sumatra/Java)", "Caribbean"]
    },
    ("convergent", "continental", "continental"): {
        "subtype": "Continental - Continental Convergent (Orogeny / Collision)",
        "mechanism": "Two thick, light felsic crusts cannot sink; folding, faulting, and compression (accordion effect) result.",
        "landforms": [
            "The planet's highest mountain ranges",
            "Wide high plateaus",
            "Deep continental roots"
        ],
        "earthquakes": "Very strong and widespread",
        "volcanism": "None or extremely rare",
        "real_world_examples": ["Himalayas (India - Eurasia)"]
    },
    ("divergent", "oceanic", "oceanic"): {
        "subtype": "Oceanic - Oceanic Divergent (Mid-Ocean Ridge)",
        "mechanism": "Plates separate and rising mantle material forms new mafic ocean crust.",
        "landforms": [
            "Mid-ocean ridge (underwater mountain range)",
            "Rift valley along the ridge crest",
            "Volcanic islands where the ridge breaks the surface"
        ],
        "earthquakes": "Moderate and shallow",
        "volcanism": "Continuous basaltic volcanism",
        "real_world_examples": ["Mid-Atlantic Ridge", "Iceland"]
    },
    ("divergent", "continental", "continental"): {
        "subtype": "Continental - Continental Divergent (Continental Rift)",
        "mechanism": "The continent thins and splits; over time it drops below sea level and opens a new sea/ocean.",
        "landforms": [
            "Continental rift valley",
            "Volcanoes around the rift",
            "Narrow inland sea at a late stage"
        ],
        "earthquakes": "Moderate",
        "volcanism": "Active rift volcanism",
        "real_world_examples": ["East African Rift Valley", "Red Sea (late stage)"]
    },
    ("divergent", "oceanic", "continental"): {
        "subtype": "Oceanic - Continental Divergent (Transitional Phase)",
        "mechanism": "The gap fills quickly with rising magma and seawater, producing new ocean crust.",
        "landforms": [
            "Soon becomes an oceanic - oceanic divergent boundary (mid-ocean ridge)"
        ],
        "earthquakes": "Moderate and shallow",
        "volcanism": "Ridge volcanism",
        "real_world_examples": ["Transitional tectonic phase; not permanent"]
    },
    ("transform", "continental", "continental"): {
        "subtype": "Continental - Continental Transform (Transform Fault)",
        "mechanism": "Plates grind past each other horizontally; no crust is created or destroyed.",
        "landforms": [
            "Long linear fault lines",
            "Offset riverbeds and ridges (no major mountains/trenches)"
        ],
        "earthquakes": "Frequent and destructive",
        "volcanism": "None",
        "real_world_examples": ["San Andreas Fault (California)"]
    },
    ("transform", "oceanic", "oceanic"): {
        "subtype": "Oceanic - Oceanic Transform (Fracture Zone)",
        "mechanism": "Spherical geometry offsets mid-ocean ridges at right angles at intervals.",
        "landforms": [
            "Fracture zones stepping the mid-ocean ridge"
        ],
        "earthquakes": "Shallow earthquakes",
        "volcanism": "None",
        "real_world_examples": ["Mid-Atlantic Ridge fracture zones"]
    },
    ("transform", "oceanic", "continental"): {
        "subtype": "Oceanic - Continental Transform",
        "mechanism": "Oceanic and continental crust slide past each other horizontally along the coast.",
        "landforms": [
            "Steep coastal cliffs and linear coastal faults"
        ],
        "earthquakes": "Frequent and strong",
        "volcanism": "None or very low",
        "real_world_examples": ["Queen Charlotte Fault (West Coast of Canada)"]
    }
}


def classify_boundary(crust_a: str, crust_b: str, motion: str) -> dict:
    crust_a = crust_a.strip().lower()
    crust_b = crust_b.strip().lower()
    motion = motion.strip().lower()

    pair = tuple(sorted([crust_a, crust_b], reverse=True))  # ('oceanic', 'continental') order
    if pair == ("continental", "oceanic"):
        pair = ("oceanic", "continental")

    key = (motion, pair[0], pair[1])
    if key not in BOUNDARY_DB:
        raise ValueError(f"Invalid combination: motion={motion}, crust_a={crust_a}, crust_b={crust_b}")

    result = dict(BOUNDARY_DB[key])
    result["input"] = {"crust_a": crust_a, "crust_b": crust_b, "motion": motion}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Classifies landforms from the crust types and relative motion of two plates."
    )
    parser.add_argument("--crust-a", choices=["continental", "oceanic"], help="Crust type of the first plate")
    parser.add_argument("--crust-b", choices=["continental", "oceanic"], help="Crust type of the second plate")
    parser.add_argument("--motion", choices=["convergent", "divergent", "transform"], help="Boundary motion type")
    parser.add_argument("--list-all", action="store_true", help="List all 9 boundary combinations")
    parser.add_argument("--format", choices=["json", "text"], default="json", help="Output format")
    args = parser.parse_args()

    if args.list_all:
        all_items = [
            classify_boundary(ca, cb, m)
            for (m, ca, cb) in BOUNDARY_DB.keys()
        ]
        if args.format == "json":
            print(json.dumps(all_items, ensure_ascii=False, indent=2))
        else:
            for item in all_items:
                print(f"- {item['subtype']} -> {', '.join(item['landforms'])}")
        return 0

    if not (args.crust_a and args.crust_b and args.motion):
        parser.error("--crust-a, --crust-b, and --motion are required unless --list-all is used.")

    res = classify_boundary(args.crust_a, args.crust_b, args.motion)
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Subtype   : {res['subtype']}")
        print(f"Mechanism : {res['mechanism']}")
        print(f"Landforms : {', '.join(res['landforms'])}")
        print(f"Earthquake: {res['earthquakes']}")
        print(f"Volcanism : {res['volcanism']}")
        print(f"Examples  : {', '.join(res['real_world_examples'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
