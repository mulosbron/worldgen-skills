#!/usr/bin/env python3
"""
triple_junction_validator.py
Validates a tectonic plate boundary graph (JSON):
1. Triple junction rule: no more than 3 boundary edges may meet at a node (no X-crossings).
2. 2:1 equirectangular left-right wrap continuity check.
3. Crust distribution and water ratio warnings.
"""

import argparse
import json
import sys
from collections import defaultdict


def validate_plate_graph(data: dict) -> dict:
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    edges = data.get("edges", [])
    plates = data.get("plates", [])

    degree = defaultdict(int)
    adj = defaultdict(list)
    errors = []
    warnings = []

    for edge in edges:
        u, v = edge["from"], edge["to"]
        if u not in nodes or v not in nodes:
            errors.append(f"Undefined node reference: {u} -> {v}")
            continue
        degree[u] += 1
        degree[v] += 1
        adj[u].append(v)
        adj[v].append(u)

    # 1. Triple junction (degree <= 3) check
    x_junctions = []
    dangling_nodes = []
    for node_id, deg in degree.items():
        if deg > 3:
            x_junctions.append({"node_id": node_id, "degree": deg, "coords": nodes[node_id]})
            errors.append(
                f"X-crossing violation: {deg} boundaries meet at node '{node_id}' (max 3: T or Y junction)."
            )
        elif deg == 1:
            n = nodes[node_id]
            # Dangling fault warning unless on the left/right edge (x=0 or x=1)
            x = n.get("x", 0.5)
            if not (abs(x) < 1e-6 or abs(x - 1.0) < 1e-6):
                dangling_nodes.append(node_id)
                warnings.append(
                    f"Open-ended boundary: node '{node_id}' has one connection and is not on the map edge (close it unless it is an active rift)."
                )

    # 2. Left (x=0) and right (x=1) edge match check (2:1 wrap)
    left_y = sorted([round(n["y"], 3) for n in nodes.values() if abs(n.get("x", -1)) < 1e-6])
    right_y = sorted([round(n["y"], 3) for n in nodes.values() if abs(n.get("x", -1) - 1.0) < 1e-6])
    wrap_ok = (left_y == right_y)
    if not wrap_ok:
        errors.append(
            f"2:1 globe wrap error: left edge y={left_y} does not match right edge y={right_y}."
        )

    # 3. Plate count and continental/oceanic ratio
    total_plates = len(plates)
    oceanic_count = sum(1 for p in plates if p.get("crust") == "oceanic")
    continental_count = sum(1 for p in plates if p.get("crust") == "continental")
    if total_plates > 0:
        if oceanic_count == 0:
            warnings.append("No oceanic plate defined; on Earth-like planets the large plates should be oceanic.")
        if total_plates < 6:
            warnings.append(f"Total plate count ({total_plates}) is low; 12-30 plates are recommended for Earth-like variety.")

    return {
        "valid": len(errors) == 0,
        "summary": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "total_plates": total_plates,
            "continental_plates": continental_count,
            "oceanic_plates": oceanic_count,
            "x_junction_violations": len(x_junctions),
            "east_west_wrap_matched": wrap_ok
        },
        "errors": errors,
        "warnings": warnings,
        "x_junctions": x_junctions,
        "dangling_nodes": dangling_nodes
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validates a tectonic plate boundary graph for the triple junction rule (no X-crossings) and 2:1 wrap."
    )
    parser.add_argument("--input", required=True, help="Path to the plate graph JSON file")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    report = validate_plate_graph(data)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
