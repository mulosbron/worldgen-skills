#!/usr/bin/env python3
"""CLI tool for generating, benchmarking, and debugging two-pass WFC village maps.

Examples:
    python3 tools/wfc_cli.py generate --seed 1 --width 8 --height 6
    python3 tools/wfc_cli.py generate --seed 7 --png out/village_7.png --json out/village_7.json
    python3 tools/wfc_cli.py benchmark --seeds 200 --detail-seeds 12
    python3 tools/wfc_cli.py debug-steps --seed 1 --steps 5
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

# Allow running directly from repo root or tools/
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "python"))

from render_debug import (  # noqa: E402
    remaining_options_grid,
    render_details_ascii,
    render_layout_ascii,
    render_village_png,
)
from village import DETAILS, details, ground, layout  # noqa: E402


def cmd_generate(args: argparse.Namespace) -> int:
    lay = layout(args.width, args.height, args.seed)
    if lay is None:
        print(f"ERROR: Layout failed to solve for seed={args.seed}", file=sys.stderr)
        return 1

    det = None if args.no_details else details(lay, args.seed)
    if not args.no_details and det is None:
        print(f"ERROR: Detail pass failed for seed={args.seed}", file=sys.stderr)
        return 1

    print(f"=== Pass 1 Layout ({args.width}x{args.height}, seed={args.seed}, attempt={lay.meta['attempt']}) ===")
    print(render_layout_ascii(lay))

    if det is not None:
        print(f"\n=== Pass 2 Details ({det.width}x{det.height}, seed={args.seed}) ===")
        print(render_details_ascii(lay, det))

    if args.png:
        out_png = render_village_png(lay, det, args.png, spot_px=args.spot_px)
        print(f"\nSaved PNG preview: {out_png}")

    if args.json:
        payload = {
            "seed": args.seed,
            "width": lay.width,
            "height": lay.height,
            "attempt": lay.meta["attempt"],
            "layout_result": lay.result,
            "layout_kinds": [lay.modules[m]["kind"] for m in lay.result],
            "dual_grid_grass": ground(lay),
            "detail_width": det.width if det else 0,
            "detail_height": det.height if det else 0,
            "detail_result": det.result if det else [],
            "detail_kinds": [DETAILS[m]["kind"] for m in det.result] if det else [],
        }
        out_json = Path(args.json)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Saved JSON map data: {out_json}")

    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    t0 = time.perf_counter()
    lay_counts: Counter[str] = Counter()
    det_counts: Counter[str] = Counter()
    retries = 0
    lay_failures = 0
    det_failures = 0

    for seed in range(1, args.seeds + 1):
        lay = layout(args.width, args.height, seed)
        if lay is None:
            lay_failures += 1
            continue
        if lay.meta["attempt"] > 0:
            retries += 1
        for m in lay.result:
            lay_counts[lay.modules[m]["kind"]] += 1

        if seed <= args.detail_seeds:
            det = details(lay, seed)
            if det is None:
                det_failures += 1
            else:
                for m in det.result:
                    det_counts[DETAILS[m]["kind"]] += 1

    elapsed = time.perf_counter() - t0
    print(f"Benchmark complete in {elapsed:.3f}s")
    print(f"Layout seeds: {args.seeds} | failures: {lay_failures} | retries: {retries}")
    print("Layout placement histogram:", dict(lay_counts))
    print(f"Detail seeds: {args.detail_seeds} | failures: {det_failures}")
    print("Detail placement histogram:", dict(det_counts))

    # Warn if any detail module never fired
    never_fired = [m["kind"] for m in DETAILS if det_counts[m["kind"]] == 0]
    if never_fired and args.detail_seeds > 0:
        print(f"WARNING: Detail modules never placed: {sorted(set(never_fired))}")
    return 0 if (lay_failures == 0 and det_failures == 0) else 1


def cmd_debug_steps(args: argparse.Namespace) -> int:
    for step in range(args.steps + 1):
        grid = remaining_options_grid(args.width, args.height, args.seed, step)
        print(f"=== Step {step} (remaining options per cell) ===")
        for row in grid:
            print(" ".join(f"{v:2d}" for v in row))
        print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Two-pass WFC village map CLI tool.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", help="Generate a village map for a given seed.")
    p_gen.add_argument("--seed", type=int, default=1)
    p_gen.add_argument("--width", type=int, default=8)
    p_gen.add_argument("--height", type=int, default=6)
    p_gen.add_argument("--no-details", action="store_true")
    p_gen.add_argument("--png", type=str, default="")
    p_gen.add_argument("--json", type=str, default="")
    p_gen.add_argument("--spot-px", type=int, default=8)
    p_gen.set_defaults(func=cmd_generate)

    p_bench = sub.add_parser("benchmark", help="Run batch seeds and report histograms.")
    p_bench.add_argument("--seeds", type=int, default=200)
    p_bench.add_argument("--detail-seeds", type=int, default=12)
    p_bench.add_argument("--width", type=int, default=8)
    p_bench.add_argument("--height", type=int, default=6)
    p_bench.set_defaults(func=cmd_benchmark)

    p_dbg = sub.add_parser("debug-steps", help="Show remaining options shrinking per step.")
    p_dbg.add_argument("--seed", type=int, default=1)
    p_dbg.add_argument("--width", type=int, default=8)
    p_dbg.add_argument("--height", type=int, default=6)
    p_dbg.add_argument("--steps", type=int, default=5)
    p_dbg.set_defaults(func=cmd_debug_steps)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
