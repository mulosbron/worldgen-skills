#!/usr/bin/env python3
"""
Settlement & Port Viability Scorer
Evaluates a candidate settlement or port location based on water access,
shelter, depth, ice-free status, trade routes, chokepoints, resources, and hinterland.
"""

import argparse
import json


def score_location(args) -> dict:
    score = 0
    reasons = []
    risks = []

    if args.fresh_water:
        score += 25
        reasons.append("Fresh water access (+25)")
    else:
        risks.append("No fresh water source: growth is severely limited (underground/dwarven exception aside).")

    if args.hinterland:
        score += 15
        reasons.append("Agricultural support network and surrounding villages (+15)")
    else:
        risks.append("Missing food support network: a large city cannot survive alone in empty land.")

    if args.trade_route:
        score += 15
        reasons.append("On a trade route or crossroads (+15)")
    if args.chokepoint:
        score += 10
        reasons.append("Controls a strategic strait / pass (+10)")
    if args.resources:
        score += 10
        reasons.append("Near a mine, timber, or valuable resource (+10)")

    if args.port:
        if args.sheltered_bay:
            score += 10
            reasons.append("Sheltered bay/gulf/river mouth (+10)")
        else:
            risks.append("Port on open coast: wind and waves endanger ships.")
        if args.deep_water:
            score += 8
            reasons.append("Deep, reef-free water (+8)")
        else:
            risks.append("Shallow water or reef hazard: large ships can run aground.")
        if args.ice_free:
            score += 7
            reasons.append("Ice-free sea all year (+7)")
        else:
            risks.append("Harbor freezes in winter: year-round trade is interrupted.")
    else:
        # Normalize non-port max score to 100
        score = min(100, int(round(score * (100.0 / 75.0))))

    verdict = "Excellent Site" if score >= 80 else ("Suitable Site" if score >= 60 else ("Risky / Needs Special Justification" if score >= 40 else "Poor Site"))

    return {
        "name": args.name,
        "is_port": args.port,
        "viability_score": min(100, score),
        "verdict": verdict,
        "strengths": reasons,
        "risks": risks,
    }


def main():
    parser = argparse.ArgumentParser(description="Settlement and port city site scorer.")
    parser.add_argument("--name", required=True, help="Settlement name")
    parser.add_argument("--port", action="store_true", help="Is it a port city?")
    parser.add_argument("--fresh-water", action="store_true", help="Is there a river, lake, or other fresh water?")
    parser.add_argument("--hinterland", action="store_true", help="Is there a farming and village support network?")
    parser.add_argument("--trade-route", action="store_true", help="Is it on a trade route?")
    parser.add_argument("--chokepoint", action="store_true", help="Is it a strategic pass/strait?")
    parser.add_argument("--resources", action="store_true", help="Is there a valuable natural resource?")
    parser.add_argument("--sheltered-bay", action="store_true", help="Is it a sheltered bay/harbor?")
    parser.add_argument("--deep-water", action="store_true", help="Is the water deep and reef-free?")
    parser.add_argument("--ice-free", action="store_true", help="Is it ice-free all year?")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = score_location(args)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"Settlement: {res['name']} ({'Port City' if res['is_port'] else 'Inland Settlement'})")
        print(f"Score     : {res['viability_score']}/100 -> {res['verdict']}")
        if res["strengths"]:
            print("Strengths:")
            for s in res["strengths"]:
                print(f"  + {s}")
        if res["risks"]:
            print("Risks:")
            for r in res["risks"]:
                print(f"  - {r}")


if __name__ == "__main__":
    main()
