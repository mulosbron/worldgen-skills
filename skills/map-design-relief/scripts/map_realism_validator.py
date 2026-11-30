#!/usr/bin/env python3
"""
Map Realism Validator
Audits a JSON world/region map specification against hydrological, tectonic,
climate, rain-shadow, settlement, port, and diegetic cartography rules.
"""

import argparse
import json
import sys
from pathlib import Path


def validate_map(spec: dict) -> dict:
    issues = []
    passes = []
    score = 100

    def add_issue(severity: str, category: str, item: str, message: str, penalty: int):
        nonlocal score
        issues.append({
            "severity": severity,
            "category": category,
            "item": item,
            "message": message,
            "penalty": penalty,
        })
        score = max(0, score - penalty)

    # 1. Scale check
    scale = spec.get("scale", {})
    if not scale or not scale.get("miles_per_unit"):
        add_issue("HIGH", "Scale", "Global", "Map scale (miles_per_unit) is not defined. Lock the scale at Level 1.", 10)
    else:
        passes.append(f"Scale defined: {scale.get('type', 'unspecified')} ({scale.get('miles_per_unit')} miles/unit).")

    # 2. Rivers check
    for r in spec.get("rivers", []):
        name = r.get("name", "Unnamed River")
        if r.get("coast_to_coast"):
            add_issue("CRITICAL", "Hydrology", name, "A river cannot run coast to coast; this is a strait separating two landmasses.", 15)
        if r.get("splits_downstream") and not r.get("is_delta"):
            add_issue("HIGH", "Hydrology", name, "Rivers do not fork downstream (except deltas); tributaries must converge.", 12)
        if not r.get("flows_downhill", True):
            add_issue("CRITICAL", "Hydrology", name, "River does not flow downhill (no magical exception given).", 15)
        if not r.get("coast_to_coast") and (not r.get("splits_downstream") or r.get("is_delta")) and r.get("flows_downhill", True):
            passes.append(f"River '{name}' follows hydrological rules.")

    # 3. Lakes check
    for lk in spec.get("lakes", []):
        name = lk.get("name", "Unnamed Lake")
        outflows = lk.get("outflow_rivers", 0)
        if outflows > 1:
            add_issue("HIGH", "Hydrology", name, f"Lake has {outflows} outflow rivers. Lakes have at most 1 outflow river.", 10)
        elif outflows == 0 and not lk.get("is_endorheic"):
            add_issue("MEDIUM", "Hydrology", name, "A lake with no outflow river must be marked endorheic (balanced by evaporation).", 4)
        else:
            passes.append(f"Lake '{name}' outflow count ({outflows}) is valid.")

    # 4. Mountains & Rain Shadow check
    wet_biomes = {"tropical_rainforest", "subtropical_rainforest", "temperate_broadleaf_forest", "montane_forest"}
    for m in spec.get("mountains", []):
        name = m.get("name", "Unnamed Mountain")
        mtype = m.get("type", "range")
        origin = m.get("origin", "natural")
        if mtype == "lonely" and origin not in {"volcanic", "magical"}:
            add_issue("HIGH", "Tectonics", name, "Lonely mountain! Without a volcanic or magical reason it should be part of a range.", 10)
        if mtype == "range" and not m.get("has_foothills", False):
            add_issue("LOW", "Physical Relief", name, "Range lacks a foothill transition; an abrupt rise from flat plains looks artificial.", 3)
        wb = m.get("windward_biome", "")
        lb = m.get("leeward_biome", "")
        if mtype == "range" and wb in wet_biomes and lb in wet_biomes:
            add_issue("MEDIUM", "Rain Shadow", name, "Both slopes of the range are dense forest/wet. The rain shadow should leave one slope drier.", 7)

    # 5. Climate transitions check
    extreme_pairs = {("polar", "tropical_arid"), ("polar", "tropical"), ("arctic", "desert")}
    for ct in spec.get("climate_transitions", []):
        if ct.get("adjacent") and not ct.get("magical_reason"):
            pair = (ct.get("zone_a", "").lower(), ct.get("zone_b", "").lower())
            if pair in extreme_pairs or (pair[1], pair[0]) in extreme_pairs:
                add_issue("HIGH", "Climate", f"{ct.get('region_a')} <-> {ct.get('region_b')}",
                          "Polar and hot desert/tropical regions are adjacent ('Minecraft map' error). Add a transition belt unless there is a magical reason.", 12)

    # 6. Settlements & Ports check
    for s in spec.get("settlements", []):
        name = s.get("name", "Unnamed Settlement")
        if not s.get("reason"):
            add_issue("MEDIUM", "Settlements", name, "'Why is this here?' is unanswered. Add a water, trade, resource, or strategic reason.", 5)
        if not s.get("near_water") and not s.get("underground_exception"):
            add_issue("MEDIUM", "Settlements", name, "Settlement is not near a water source.", 5)
        if not s.get("has_support_network", True):
            add_issue("LOW", "Settlements", name, "No farmland/village support network given around this settlement.", 3)
        if s.get("is_port"):
            if not s.get("sheltered_bay"):
                add_issue("MEDIUM", "Port Design", name, "Port city is not in a sheltered bay, gulf, or river mouth; it is exposed to open waves.", 6)
            if not s.get("deep_water"):
                add_issue("MEDIUM", "Port Design", name, "Port water is shallow or reef-strewn; unsuitable for large ships.", 5)
            if not s.get("ice_free"):
                add_issue("LOW", "Port Design", name, "Port is not ice-free all year; prefer a milder alternative if one exists.", 3)

    # 7. Diegetic cartography note
    dieg = spec.get("diegetic_cartography", {})
    if dieg.get("orientation_top", "North") == "North":
        passes.append("Classic North-up orientation (consider East/South/polar orientation as an alternative).")
    else:
        passes.append(f"Distinctive diegetic orientation used: top = {dieg.get('orientation_top')}.")

    return {
        "world_name": spec.get("world_name", "Unknown World"),
        "realism_score": score,
        "grade": "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 50 else "D")),
        "issue_count": len(issues),
        "issues": issues,
        "passes": passes,
    }


def format_markdown(report: dict) -> str:
    lines = [
        f"# Map Realism Audit Report: {report['world_name']}",
        f"**Realism Score:** {report['realism_score']}/100 (Grade: {report['grade']})",
        "",
        "## Issues Found",
    ]
    if not report["issues"]:
        lines.append("- No rule violations found.")
    else:
        for i in report["issues"]:
            lines.append(f"- **[{i['severity']}] {i['category']} | {i['item']}** (-{i['penalty']}): {i['message']}")
    lines.append("")
    lines.append("## Passed Checks")
    for p in report["passes"]:
        lines.append(f"- {p}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Audits a map JSON specification against realism rules.")
    parser.add_argument("input_json", help="Path to the map JSON file")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()

    spec = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    report = validate_map(spec)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(report))


if __name__ == "__main__":
    main()
