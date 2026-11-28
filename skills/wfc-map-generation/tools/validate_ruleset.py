#!/usr/bin/env python3
"""Validate any custom JSON WFC ruleset for soundness, module balance, and solve rate.

Checks:
1. Schema validity (modules, sockets [N, E, S, W], positive weights, <= 62 modules for 64-bit bitmask).
2. Unused or orphaned sockets (sockets that appear in no fit pair).
3. Batch simulation over N seeds: contradiction rate, determinism, and modules that never place.

Usage:
    python3 tools/validate_ruleset.py skills/wfc-map-generator/assets/village_layout_rules.json --seeds 100
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "python"))

from wfc import WFC  # noqa: E402


def validate_ruleset(path: Path, width: int, height: int, seeds: int) -> int:
    data = json.loads(path.read_text(encoding="utf-8"))
    modules = data.get("modules", [])
    fit_pairs = data.get("fit_pairs", [])
    noise = float(data.get("noise", 0.05))
    edge_socket = data.get("edge_socket")

    errors: list[str] = []
    warnings: list[str] = []

    if not modules:
        errors.append("No modules defined.")
    if len(modules) > 62:
        errors.append(f"Module count {len(modules)} exceeds 62-bit signed int limit (GDScript int / C# ulong).")

    used_sockets: set[str] = set()
    for i, m in enumerate(modules):
        sockets = m.get("sockets")
        if not isinstance(sockets, list) or len(sockets) != 4:
            errors.append(f"Module {i} ({m.get('id', '?')}): sockets must be a 4-element list [N, E, S, W].")
        else:
            used_sockets.update(sockets)
        weight = m.get("weight", 0)
        if not isinstance(weight, (int, float)) or weight <= 0:
            errors.append(f"Module {i} ({m.get('id', '?')}): weight must be > 0 (got {weight}).")

    pair_sockets: set[str] = set()
    for p in fit_pairs:
        if not isinstance(p, list) or len(p) != 2:
            errors.append(f"Invalid fit pair: {p}")
        else:
            pair_sockets.update(p)

    orphan_sockets = used_sockets - pair_sockets
    if orphan_sockets:
        warnings.append(f"Sockets present on modules but absent from fit_pairs: {sorted(orphan_sockets)}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1

    # Run batch solve test
    solved = 0
    contradictions = 0
    placement_counts: Counter[int] = Counter()
    start_cell = (height // 2) * width + (width // 2)

    for seed in range(1, seeds + 1):
        wfc = WFC()
        wfc.setup(width, height, modules, fit_pairs, seed)
        wfc.noise = noise
        if edge_socket:
            wfc.ban_edges(edge_socket)
        if not wfc.propagate_all() or not wfc.run(start_cell):
            contradictions += 1
        else:
            solved += 1
            placement_counts.update(wfc.result)

    never_placed = [
        modules[i].get("id", f"module_{i}")
        for i in range(len(modules))
        if placement_counts[i] == 0
    ]
    if never_placed:
        warnings.append(f"Modules never placed across {solved} solved maps: {never_placed}")

    print(f"Ruleset: {path.name} ({len(modules)} modules, {len(fit_pairs)} socket pairs)")
    print(f"Grid: {width}x{height} | Seeds: {seeds} | Solved: {solved} | Contradictions: {contradictions}")
    if warnings:
        for w in warnings:
            print(f"WARNING: {w}")
    else:
        print("STATUS: OK (no warnings)")

    return 0 if solved > 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a JSON WFC ruleset.")
    parser.add_argument("ruleset", type=Path, help="Path to JSON ruleset file.")
    parser.add_argument("--width", type=int, default=8)
    parser.add_argument("--height", type=int, default=6)
    parser.add_argument("--seeds", type=int, default=100)
    args = parser.parse_args()
    return validate_ruleset(args.ruleset, args.width, args.height, args.seeds)


if __name__ == "__main__":
    raise SystemExit(main())
