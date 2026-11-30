#!/usr/bin/env python3
"""
Worldbuilding Climate, Hydrology, Ocean Currents, Winds & Biomes CLI Tool.

Deterministic rule engine derived from physical geography and analog worldbuilding
methodologies (plate tectonics, hydrology, surface ocean gyres, sea ice, ENSO,
prevailing winds, Koppen climate zones, and story-driven biomes).

Zero external dependencies (Python 3 standard library only).
"""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# 1. OCEAN CURRENTS, SEA ICE & ENSO ENGINE
# ---------------------------------------------------------------------------

def compute_ocean_currents(
    spin: str = "prograde",
    cells_per_hemisphere: int = 3,
    season_nh: str = "summer",
    axial_tilt_deg: float = 23.5,
    water_world: bool = False,
    tidally_locked: bool = False,
    equatorial_ocean_wide_and_landlocked: bool = True,
) -> Dict[str, Any]:
    """Compute ocean current bands, gyre rotations, sea ice, and ENSO rules."""
    if spin not in ("prograde", "retrograde"):
        raise ValueError("spin must be 'prograde' or 'retrograde'")
    if cells_per_hemisphere not in (1, 3, 5, 7):
        raise ValueError("cells_per_hemisphere must be one of 1, 3, 5, 7")
    if season_nh not in ("summer", "winter"):
        raise ValueError("season_nh must be 'summer' or 'winter'")

    result: Dict[str, Any] = {
        "parameters": {
            "spin": spin,
            "cells_per_hemisphere": cells_per_hemisphere,
            "season_nh": season_nh,
            "axial_tilt_deg": axial_tilt_deg,
            "water_world": water_world,
            "tidally_locked": tidally_locked,
        }
    }

    if tidally_locked:
        result["regime"] = "tidally_locked"
        result["summary"] = (
            "Tidally locked ocean encased in nightside ice with two large "
            "hemispheric gyres on the dayside; continental shelves still split "
            "and close local loops where landmasses exist."
        )
        result["gyres"] = [
            {"hemisphere": "north", "count": 1, "note": "Large dayside-to-terminator gyre"},
            {"hemisphere": "south", "count": 1, "note": "Large dayside-to-terminator gyre"},
        ]
        result["enso"] = {"active": False, "reason": "No Earth-like trade-wind Walker circulation"}
        return result

    if water_world:
        result["regime"] = "water_world_banded"
        result["summary"] = (
            "Without continental shelves, ocean currents form uninterrupted "
            "latitudinal bands (Jupiter-like). Tip: place submerged continental "
            "shelves just below sea level to restore Earth-like gyres while "
            "keeping a water-world aesthetic."
        )
    else:
        result["regime"] = "continental_gyres"

    # Cell geometry: each hemisphere spans 0 to 90 degrees across N cells
    cell_width = 90.0 / cells_per_hemisphere
    is_prograde = spin == "prograde"

    # For prograde: cell 0 (equatorial) blows Westward (easterlies), alternating poleward
    # For retrograde: directions flip
    bands: List[Dict[str, Any]] = []
    for idx in range(cells_per_hemisphere):
        lat_start = round(idx * cell_width, 1)
        lat_end = round((idx + 1) * cell_width, 1)
        lat_mid = round((lat_start + lat_end) / 2.0, 1)

        if idx % 2 == 0:
            flow_dir = "westward" if is_prograde else "eastward"
            wind_driver = "easterlies" if is_prograde else "westerlies"
        else:
            flow_dir = "eastward" if is_prograde else "westward"
            wind_driver = "westerlies" if is_prograde else "easterlies"

        # Gyre spin in NH alternates starting clockwise for prograde subtropical gyre
        nh_gyre_spin = (
            ("clockwise" if idx % 2 == 0 else "counterclockwise")
            if is_prograde
            else ("counterclockwise" if idx % 2 == 0 else "clockwise")
        )
        sh_gyre_spin = "counterclockwise" if nh_gyre_spin == "clockwise" else "clockwise"

        bands.append({
            "cell_index": idx + 1,
            "latitude_band_deg": [lat_start, lat_end],
            "current_turn_zone_deg": [round(lat_start + cell_width * 0.33, 1), round(lat_start + cell_width * 0.67, 1)],
            "dominant_zonal_flow": flow_dir,
            "driving_winds": wind_driver,
            "nh_gyre_rotation": nh_gyre_spin,
            "sh_gyre_rotation": sh_gyre_spin,
            "midpoint_deg": lat_mid,
        })

    # Earth-like 3-cell seasonal turning guidelines
    tilt_factor = axial_tilt_deg / 23.5
    nh_summer = season_nh == "summer"
    nh_itcz_ocean = round((5.0 if nh_summer else -5.0) * tilt_factor, 1)

    result["circulation_bands"] = bands
    result["drawing_rules"] = {
        "equatorial_countercurrent": {
            "direction": "eastward" if is_prograde else "westward",
            "follows": "ITCZ / Doldrums",
            "color": "black (neutral heat transfer)",
            "equatorial_current_offset_deg": "5-10 deg poleward of countercurrent",
        },
        "continental_shelf_rule": (
            "Split currents at the full continental shelf (including submerged "
            "continental crust), not just the visible shoreline. Bypass minor coastal bays."
        ),
        "mid_latitude_turn_deg": {
            "summer_hemisphere": "closer to 50 deg (40-50 deg range)",
            "winter_hemisphere": "closer to 40 deg (40-50 deg range)",
        },
        "polar_turn_deg": {
            "summer_hemisphere": "closer to 70 deg (70-80 deg range)",
            "winter_hemisphere": "closer to 80 deg (70-80 deg range)",
        },
        "open_pole_circumpolar": {
            "direction": "westward" if is_prograde else "eastward",
            "color": "black (neutral)",
        },
        "heat_color_key": {
            "red_warm": "Flows poleward (lower to higher latitudes) -> warmer, wetter coasts, coral reefs in tropics",
            "blue_cold": "Flows equatorward (higher to lower latitudes) -> cooler, drier coasts, coastal deserts, nutrient-rich upwelling/fishing",
            "black_neutral": "Flows latitudinally (east-west) -> minimal net heat transfer",
        },
        "itcz_ocean_baseline_lat_deg": nh_itcz_ocean,
    }

    result["sea_ice"] = {
        "freezing_threshold_c": -2.0,
        "nh_extent_deg": "80-90 deg N (summer)" if nh_summer else "70-90 deg N (winter)",
        "sh_extent_deg": "70-90 deg S (winter)" if nh_summer else "80-90 deg S (summer)",
        "cold_current_coastal_tongue": (
            "Thin coastal sea ice strip can extend down to ~45 deg along eastern "
            "coasts with cold currents (minor effect on major current blocking)."
        ),
        "warm_current_cutaway": "Warm poleward currents eat into sea ice margins (like the Norwegian Current).",
        "blocking_effect": "Major sea ice sheets block surface ocean currents similarly to continental shelves.",
    }

    # ENSO rules
    if equatorial_ocean_wide_and_landlocked:
        west_side = "west" if is_prograde else "east"
        east_side = "east" if is_prograde else "west"
        result["enso"] = {
            "active": True,
            "cycle_years": "3-5 years (irregular macro-cycle)",
            "requirement": "Wide equatorial ocean landlocked on east and west (small basins are too narrow for strong ENSO).",
            "phases": {
                "neutral": f"Trade winds pile warm water in {west_side} (low pressure/rain); cold upwelling in {east_side} (high pressure/dry).",
                "la_nina": f"Intensified Walker circulation: storms & flooding in {west_side}; heatwaves & droughts in {east_side}.",
                "el_nino": f"Weakened trade winds, warm water drifts to {east_side}: storms & flooding in {east_side}; heatwaves & droughts in {west_side}.",
            },
        }
    else:
        result["enso"] = {
            "active": False,
            "reason": "Requires a wide equatorial ocean bounded by landmasses on east and west.",
        }

    return result


# ---------------------------------------------------------------------------
# 2. PREVAILING WINDS & MOUNTAIN DEFLECTION ENGINE
# ---------------------------------------------------------------------------

def compute_prevailing_winds(
    spin: str = "prograde",
    season_nh: str = "summer",
    axial_tilt_deg: float = 23.5,
    wind_bearing_deg: Optional[float] = None,
    mountain_axis_deg: Optional[float] = None,
) -> Dict[str, Any]:
    """Compute pressure zones, anticyclone spins, fronts, and optional mountain deflection."""
    is_prograde = spin == "prograde"
    nh_summer = season_nh == "summer"

    nh_subtropical_high = 35 if nh_summer else 25
    sh_subtropical_high = 25 if nh_summer else 35
    nh_polar_front = 70 if nh_summer else 60
    sh_polar_front = 60 if nh_summer else 70

    nh_anticyclone = "clockwise" if is_prograde else "counterclockwise"
    sh_anticyclone = "counterclockwise" if is_prograde else "clockwise"

    result: Dict[str, Any] = {
        "parameters": {
            "spin": spin,
            "season_nh": season_nh,
            "axial_tilt_deg": axial_tilt_deg,
        },
        "pressure_centers": {
            "itcz_low": {
                "moisture": "hot and wet (low pressure)",
                "placement": (
                    "Stays near equator over oceans; bends strongly poleward into "
                    f"the {'Northern' if nh_summer else 'Southern'} Hemisphere over "
                    "expansive warm landmasses; bends away from cold high mountain ranges."
                ),
            },
            "subtropical_highs": {
                "moisture": "warm and dry (high pressure)",
                "nh_center_lat_deg": nh_subtropical_high,
                "sh_center_lat_deg": sh_subtropical_high,
                "placement": "Place in oceans, biased toward cold coastal currents.",
                "nh_spiral_direction": nh_anticyclone,
                "sh_spiral_direction": sh_anticyclone,
            },
            "winter_continental_highs": {
                "active_hemisphere": "Southern" if nh_summer else "Northern",
                "placement": (
                    "Place over large winter landmasses (land cools faster than ocean), "
                    "centered roughly inland and skewed toward cold plateaus/currents; "
                    "can sit further poleward than oceanic subtropical highs."
                ),
            },
            "polar_highs": {
                "moisture": "cold and dry (high pressure)",
                "placement": "Center on poles, or skew toward elevated polar plateaus; stronger in winter hemisphere.",
                "nh_spiral_direction": nh_anticyclone,
                "sh_spiral_direction": sh_anticyclone,
            },
        },
        "fronts": {
            "mid_latitude_fronts": (
                "Form where expanding anticyclone spirals collide; appear between "
                "subtropical highs biased toward the western cell, slanted equatorward "
                "in the west and poleward in the east."
            ),
            "polar_front_lat_deg": {
                "nh": nh_polar_front,
                "sh": sh_polar_front,
                "moisture": "cool and moist (low pressure)",
            },
        },
        "cross_equatorial_coriolis_rule": (
            "When the ITCZ shifts wholly into the summer hemisphere, trade winds "
            "originating in the winter hemisphere cross the equator and sharply "
            "deflect in the opposite Coriolis direction as they feed into the ITCZ."
        ),
        "spiral_geometry_tip": (
            "Keep anticyclone spirals elliptical along the east-west axis rather than "
            "stretched north-south."
        ),
    }

    if wind_bearing_deg is not None and mountain_axis_deg is not None:
        # Compute acute angle between wind vector and mountain ridge axis (0..90 deg)
        diff = abs((wind_bearing_deg - mountain_axis_deg) % 180.0)
        incidence_angle = min(diff, 180.0 - diff)
        if incidence_angle >= 55.0:
            behavior = "orographic_lift_over"
            explanation = (
                f"Incidence angle is {incidence_angle:.1f} deg (roughly perpendicular). "
                "Air piles up and flows UP AND OVER the range: heavy rain/snow on "
                "windward side, strong rain shadow on leeward side."
            )
        elif incidence_angle <= 35.0:
            behavior = "deflect_around_ridge"
            explanation = (
                f"Incidence angle is {incidence_angle:.1f} deg (shallow angle). "
                "Like a slanted block of wood in a stream, the mountain range "
                "deviates and corrals the wind parallel to the ridge."
            )
        else:
            behavior = "mixed_deflection_and_lift"
            explanation = (
                f"Incidence angle is {incidence_angle:.1f} deg (oblique). "
                "Expect partial deflection along the flank combined with moderate "
                "orographic precipitation and a softened leeward rain shadow."
            )
        result["mountain_interaction"] = {
            "wind_bearing_deg": wind_bearing_deg,
            "mountain_axis_deg": mountain_axis_deg,
            "incidence_angle_deg": round(incidence_angle, 1),
            "behavior": behavior,
            "explanation": explanation,
        }

    return result


# ---------------------------------------------------------------------------
# 3. KOPPEN CLIMATE & BIOME PREDICTOR
# ---------------------------------------------------------------------------

def predict_koppen_climate(
    latitude_deg: float,
    elevation_m: float = 100.0,
    coastal_current: str = "none",
    wind_regime: str = "onshore",
    rain_shadow: bool = False,
    continentality: str = "coastal",
    monsoon_candidate: bool = False,
) -> Dict[str, Any]:
    """
    Predict Koppen climate zone and biome from analog worldbuilding inputs.
    latitude_deg: absolute latitude 0..90 (negative values normalized to abs).
    """
    abs_lat = abs(latitude_deg)
    if abs_lat > 90.0:
        raise ValueError("latitude_deg must be between -90 and 90")
    if coastal_current not in ("warm", "cold", "none"):
        raise ValueError("coastal_current must be 'warm', 'cold', or 'none'")
    if wind_regime not in ("onshore", "offshore", "parallel", "monsoon", "variable"):
        raise ValueError("wind_regime must be onshore, offshore, parallel, monsoon, or variable")
    if continentality not in ("coastal", "inland", "thin_continent", "island"):
        raise ValueError("continentality must be coastal, inland, thin_continent, or island")

    # Moisture score (-3 very dry to +3 very wet)
    moisture_score = 0
    moisture_factors: List[str] = []

    if abs_lat <= 10:
        moisture_score += 2
        moisture_factors.append("ITCZ low-pressure belt (+2)")
    elif 20 <= abs_lat <= 32:
        moisture_score -= 2
        moisture_factors.append("Subtropical high-pressure ridge / Horse Latitudes (-2)")
    elif 55 <= abs_lat <= 70:
        moisture_score += 1
        moisture_factors.append("Polar front low-pressure belt (+1)")
    elif abs_lat > 70:
        moisture_score -= 2
        moisture_factors.append("Polar high-pressure cold dry air (-2)")

    if coastal_current == "warm":
        moisture_score += 2
        moisture_factors.append("Warm coastal current increases evaporation (+2)")
    elif coastal_current == "cold":
        moisture_score -= 2
        moisture_factors.append("Cold coastal current suppresses evaporation (-2)")

    if wind_regime == "onshore":
        moisture_score += 1
        moisture_factors.append("Onshore prevailing winds bring oceanic moisture (+1)")
    elif wind_regime in ("offshore", "parallel"):
        moisture_score -= 1
        moisture_factors.append(f"{wind_regime.capitalize()} winds limit marine rainfall (-1)")
    elif wind_regime == "monsoon":
        moisture_score += 1
        moisture_factors.append("Seasonal wind reversal brings intense monsoon rains (+1)")

    if rain_shadow:
        moisture_score -= 3
        moisture_factors.append("Mountain rain shadow strips moisture (-3)")

    if continentality == "inland":
        moisture_score -= 1
        moisture_factors.append("Continental interior reduces moisture and amplifies seasonal swings (-1)")
    elif continentality in ("thin_continent", "island"):
        moisture_score += 1
        moisture_factors.append("Oceanic moderation increases humidity/fog (+1)")

    # Altitude override check (>800m Artifexian rule + Video 1 vertical micro-biomes)
    altitude_note = None
    if elevation_m >= 3500:
        altitude_zone = "Snow-capped / Nival Peak (bare rock, ice, thin oxygen)"
    elif elevation_m >= 2200:
        altitude_zone = "Alpine Tundra (tough scrubby plants, cold, thin air)"
    elif elevation_m >= 1000:
        altitude_zone = "Montane / Highland (cooler temperate conifers/deciduous; e.g. Lesotho >1000m)"
    elif elevation_m >= 800:
        altitude_zone = "Highland Transition (mark separately from base lowland Koppen map)"
    else:
        altitude_zone = "Lowland (standard base Koppen rules apply)"

    if elevation_m >= 800:
        altitude_note = (
            f"Elevation {elevation_m:.0f}m exceeds 800m base-map threshold: "
            f"apply altitudinal cooling -> {altitude_zone}."
        )

    # Primary Koppen classification
    koppen_code = ""
    climate_name = ""
    biome = ""
    fog_note = None

    if abs_lat >= 72:
        koppen_code = "EF"
        climate_name = "Ice Cap"
        biome = "Polar Ice Cap / Frozen Desert"
    elif abs_lat >= 62:
        koppen_code = "ET"
        climate_name = "Tundra"
        biome = "Arctic Tundra (permafrost, moss, shrubs, treeless)"
    elif abs_lat >= 50:
        if rain_shadow or moisture_score <= -3:
            koppen_code = "BSk"
            climate_name = "Cold Steppe"
            biome = "Cold Semi-Arid Grassland"
        else:
            koppen_code = "Dfc"
            climate_name = "Subarctic"
            biome = "Taiga / Boreal Forest (tall thin evergreens, long dark snowy winters)"
    elif abs_lat >= 35:
        if rain_shadow and moisture_score <= -2:
            koppen_code = "BWk"
            climate_name = "Cold Desert"
            biome = "Cold / Rain-Shadow Desert (e.g. Gobi-like)"
        elif moisture_score <= -1:
            koppen_code = "BSk"
            climate_name = "Cold Steppe"
            biome = "Temperate Grassland / Steppe"
        elif coastal_current == "warm" and wind_regime == "onshore":
            koppen_code = "Cfb"
            climate_name = "Oceanic Temperate"
            biome = "Temperate Evergreen / Conifer Rainforest (cool, steady rain)"
        else:
            koppen_code = "Cfa/Dfb"
            climate_name = "Temperate"
            biome = "Temperate Deciduous Forest (balanced year-round rain, four seasons)"
    else:
        # Hadley Cell (0 - 35 deg) — exact Artifexian Video 5 rules
        if abs_lat <= 10 and moisture_score >= 2 and not rain_shadow:
            koppen_code = "Af"
            climate_name = "Tropical Rainforest"
            biome = "Tropical Jungle / Rainforest (dense canopy, poor soil, peak biodiversity)"
        elif (
            (5 <= abs_lat <= 20 and (wind_regime == "monsoon" or monsoon_candidate))
            or (5 <= abs_lat <= 15 and wind_regime == "onshore" and moisture_score >= 1 and not rain_shadow)
        ):
            koppen_code = "Am"
            climate_name = "Tropical Monsoon"
            biome = "Tropical Monsoon Forest (long hot wet summers, short warm dry winters)"
        elif (
            (abs_lat <= 20 and moisture_score >= 0 and not rain_shadow)
            or (abs_lat <= 30 and coastal_current == "warm" and moisture_score >= 1 and not rain_shadow)
        ):
            koppen_code = "Aw"
            climate_name = "Tropical Savanna"
            biome = "Tropical Savanna (tall grasses, scattered trees, distinct wet/dry seasons, nomadic/migratory ecology)"
        elif moisture_score <= -2 or (10 <= abs_lat <= 30 and (rain_shadow or coastal_current == "cold" or wind_regime == "offshore")):
            koppen_code = "BWh"
            climate_name = "Hot Desert"
            biome = "Hot Desert (sand dunes/rock, sparse cacti/shrubs, low biodiversity)"
            if continentality in ("thin_continent", "island"):
                fog_note = "Thin landmass/island moderates desert temperatures and produces heavy coastal fog."
        else:
            koppen_code = "BSh"
            climate_name = "Hot Steppe"
            biome = "Hot Semi-Arid Steppe (transition band between desert and savanna/temperate)"

    cultural_hooks: List[str] = []
    if koppen_code.startswith("BW"):
        cultural_hooks.append("Water scarcity drives nomadic pastoralism, oasis control, or cistern engineering.")
    if koppen_code == "Aw":
        cultural_hooks.append("Seasonal wet/dry cycles favor migratory herds, mobile tribes, and open-plain warfare.")
    if koppen_code == "Af":
        cultural_hooks.append("Poor tropical soils & dense canopy push riverine transport, stilt housing, and forest foraging.")
    if coastal_current == "cold":
        cultural_hooks.append("Cold upwelling waters create rich coastal fisheries despite arid onshore terrain.")
    if coastal_current == "warm" and abs_lat <= 25:
        cultural_hooks.append("Warm tropical waters support coral reefs, lagoons, and maritime trade hubs.")
    if elevation_m >= 1000:
        cultural_hooks.append("High elevation fosters defensible isolation, cold-weather attire, and distinct highland identity.")

    return {
        "inputs": {
            "latitude_deg": latitude_deg,
            "elevation_m": elevation_m,
            "coastal_current": coastal_current,
            "wind_regime": wind_regime,
            "rain_shadow": rain_shadow,
            "continentality": continentality,
            "monsoon_candidate": monsoon_candidate,
        },
        "classification": {
            "koppen_code": koppen_code,
            "climate_name": climate_name,
            "biome": biome,
            "altitude_zone": altitude_zone,
        },
        "moisture_analysis": {
            "score": moisture_score,
            "factors": moisture_factors,
        },
        "notes": [n for n in (altitude_note, fog_note) if n],
        "cultural_and_story_hooks": cultural_hooks,
    }


# ---------------------------------------------------------------------------
# 4. RIVER NETWORK HYDROLOGY VALIDATOR
# ---------------------------------------------------------------------------

def validate_river_network(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a river network JSON:
    - Nodes: {id, name, elevation_m, type (source|confluence|floodplain|lake|delta|mouth)}
    - Edges: {from, to, magical_override (bool, optional), magic_reason (str, optional)}
    Checks: water strictly flows downhill, single outflow (no impossible splits except deltas),
    and identifies settlement hotspots and altitude transitions.
    """
    nodes = {n["id"]: n for n in data.get("nodes", [])}
    edges = data.get("edges", [])

    errors: List[str] = []
    warnings: List[str] = []
    magic_overrides: List[str] = []
    out_degree: Dict[str, int] = {nid: 0 for nid in nodes}
    in_degree: Dict[str, int] = {nid: 0 for nid in nodes}

    for idx, edge in enumerate(edges):
        src = edge.get("from")
        dst = edge.get("to")
        if src not in nodes or dst not in nodes:
            errors.append(f"Edge #{idx}: unknown node '{src}' -> '{dst}'")
            continue
        out_degree[src] += 1
        in_degree[dst] += 1

        src_elev = nodes[src].get("elevation_m", 0)
        dst_elev = nodes[dst].get("elevation_m", 0)
        if dst_elev > src_elev:
            if edge.get("magical_override"):
                magic_overrides.append(
                    f"Intentional magic override on {src} ({src_elev}m) -> {dst} ({dst_elev}m): "
                    f"{edge.get('magic_reason', 'No reason specified')}"
                )
            else:
                errors.append(
                    f"PHYSICS VIOLATION: Water flows UPHILL from '{src}' ({src_elev}m) "
                    f"to '{dst}' ({dst_elev}m). Fix elevations or set magical_override=true."
                )
        elif dst_elev == src_elev and nodes[src].get("type") not in ("lake", "delta", "floodplain"):
            warnings.append(
                f"Flat gradient ({src_elev}m -> {dst_elev}m) between '{src}' and '{dst}'. "
                "Consider slow meandering marsh/floodplain."
            )

    # Check splitting (rivers normally merge, only split in deltas or braided floodplains)
    for nid, deg in out_degree.items():
        if deg > 1 and nodes[nid].get("type") not in ("delta", "floodplain"):
            warnings.append(
                f"River splits at '{nid}' (type={nodes[nid].get('type')}, outflows={deg}). "
                "Natural rivers merge rather than split except in flat deltas/braided plains."
            )

    # Identify settlement hotspots
    hotspots = []
    for nid, node in nodes.items():
        ntype = node.get("type", "")
        if in_degree[nid] >= 2 or ntype in ("confluence", "floodplain", "delta", "mouth"):
            reasons = []
            if in_degree[nid] >= 2 or ntype == "confluence":
                reasons.append("river confluence (trade & transport hub)")
            if ntype == "floodplain":
                reasons.append("fertile sediment floodplain (agriculture & irrigation bureaucracy)")
            if ntype in ("delta", "mouth"):
                reasons.append("estuary/delta port (sea-to-river trade choke point)")
            hotspots.append({
                "node_id": nid,
                "name": node.get("name", nid),
                "elevation_m": node.get("elevation_m"),
                "reasons": reasons,
            })

    return {
        "valid": len(errors) == 0,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "errors": errors,
        "warnings": warnings,
        "magical_overrides": magic_overrides,
        "settlement_hotspots": hotspots,
    }


# ---------------------------------------------------------------------------
# 5. FULL WORLD MAP 9-FACTS AUDITOR
# ---------------------------------------------------------------------------

def audit_world_map(world: Dict[str, Any]) -> Dict[str, Any]:
    """Audit a world JSON against the 9 Geography Facts + Climate Coherence checks."""
    checks: List[Dict[str, Any]] = []

    def add_check(rule_id: str, passed: bool, message: str, severity: str = "error"):
        checks.append({
            "rule": rule_id,
            "status": "PASS" if passed else ("WARN" if severity == "warning" else "FAIL"),
            "message": message,
        })

    # Fact 1: Plate tectonics
    plates = world.get("tectonic_plates", [])
    add_check(
        "1_plate_tectonics",
        len(plates) >= 2,
        f"Found {len(plates)} tectonic plates." if len(plates) >= 2
        else "No tectonic plates defined. Sketch at least 2 interacting plates to justify mountains, valleys, and volcanoes.",
    )

    # Fact 2: Rivers
    rivers = world.get("river_network")
    if rivers:
        r_res = validate_river_network(rivers)
        add_check(
            "2_water_flows_downhill",
            r_res["valid"],
            "All rivers follow downhill elevation rules." if r_res["valid"]
            else f"{len(r_res['errors'])} hydrological error(s): {'; '.join(r_res['errors'])}",
        )
    else:
        add_check("2_water_flows_downhill", False, "No river_network defined.", "warning")

    # Fact 3: Latitude & Climate Zones
    has_equator = "axial_tilt_deg" in world and "spin" in world
    add_check(
        "3_climate_zones",
        has_equator,
        f"Planetary climate parameters set (spin={world.get('spin')}, tilt={world.get('axial_tilt_deg')} deg)."
        if has_equator else "Missing planetary spin/axial_tilt_deg for latitude climate zones.",
        "warning",
    )

    # Fact 4 & 5: Regions check (cold currents, rain shadows)
    regions = world.get("regions", [])
    rain_shadow_issues = []
    for reg in regions:
        if reg.get("rain_shadow") and reg.get("assigned_biome", "").lower() in ("rainforest", "jungle"):
            if not reg.get("magical_override"):
                rain_shadow_issues.append(reg.get("name", "unnamed"))
    add_check(
        "4_5_currents_and_rain_shadows",
        len(rain_shadow_issues) == 0,
        "No unmotivated rainforests inside rain shadows." if not rain_shadow_issues
        else f"Rain-shadow conflict in regions (needs magical_override or arid biome): {', '.join(rain_shadow_issues)}",
    )

    # Fact 6: Altitude diversity
    high_regions = [r for r in regions if r.get("elevation_m", 0) >= 1000]
    add_check(
        "6_altitude_microbiomes",
        len(high_regions) > 0,
        f"{len(high_regions)} highland region(s) >= 1000m defined for vertical biome diversity."
        if high_regions else "Consider adding highland (>1000m) zones for vertical micro-biomes.",
        "warning",
    )

    # Fact 7: Islands
    islands = world.get("islands", [])
    bad_islands = [i.get("name") for i in islands if i.get("origin") not in ("volcanic", "coral", "continental_fragment", "magical")]
    add_check(
        "7_island_origins",
        len(bad_islands) == 0,
        f"{len(islands)} island(s) have valid geological/coral/magical origins." if not bad_islands
        else f"Islands missing valid origin (volcanic/coral/continental_fragment/magical): {', '.join(bad_islands)}",
        "warning",
    )

    # Fact 8: Coastlines
    coasts = world.get("coastal_features", [])
    add_check(
        "8_coastal_features",
        len(coasts) > 0,
        f"{len(coasts)} coastal feature(s) (fjords, bays, peninsulas) mapped for harbors & choke points."
        if coasts else "No coastal features (fjords/bays/peninsulas) listed yet.",
        "warning",
    )

    # Fact 9: Glaciers
    glaciers = world.get("glacial_features", [])
    add_check(
        "9_glacial_legacy",
        len(glaciers) > 0,
        f"{len(glaciers)} glacial feature(s) (moraines, fjords, isostatic rebound, ice walls) noted."
        if glaciers else "No glacial legacy features defined (optional for ice-free worlds).",
        "warning",
    )

    passed_count = sum(1 for c in checks if c["status"] == "PASS")
    failed_count = sum(1 for c in checks if c["status"] == "FAIL")
    return {
        "world_name": world.get("name", "Unnamed World"),
        "summary": {
            "passed": passed_count,
            "warnings": sum(1 for c in checks if c["status"] == "WARN"),
            "failed": failed_count,
            "overall_pass": failed_count == 0,
        },
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# 6. BIOME & ECOLOGY DOSSIER SCAFFOLDER
# ---------------------------------------------------------------------------

def scaffold_biome_dossier(
    name: str,
    koppen_code: str = "BWh",
    elevation_m: float = 200.0,
    seasons_pattern: str = "4 seasons (or specify wet/dry, 6-season, magical)",
    water_regime: str = "scarce",
) -> str:
    """Generate a narrative-first Markdown Biome Dossier following World Anvil methodology."""
    return f"""# Biome Dossier: {name}

## 1. Geographic & Climate Anchor
- **Koppen Classification:** `{koppen_code}`
- **Base Elevation:** `{elevation_m:.0f} m`
- **Water Regime:** `{water_regime}` (Too little / Too much / Balanced / Acidic / Alkaline)
- **Seasonal Pattern:** {seasons_pattern}
- **Intentional Magic / Physics Overrides:** None (or describe explicit world-rule exception)

## 2. Landscape & Mobility
- **Terrain Relief:** [Steep ravines / Rolling hills / Flat floodplain / Glacial fjords]
- **Major Water Bodies:** [Rivers, coastlines, lagoons, seasonal basins]
- **Travel & Mounts:** [How terrain & water dictate vehicles, ships, pack animals, or foot travel]
- **Agricultural Feasibility:** [Fertile silt, terraced slopes, oasis farming, or nomadic foraging]

## 3. Climate Variance & Environmental Phenomena
- **Annual Variance:** [Stable year-round vs. extreme seasonal swings]
- **Biological Adaptations:** [Hibernation, aestivation, shedding fur/skin, migration cycles]
- **Recurring Events:** [Flooding, monsoon reversal, ENSO droughts, nutrient dust winds, extreme tides]

## 4. Biomass Pyramid (No Gaping Holes)
- **Producers (Abundant):** [Plants, algae, fungi, or magic/thermal energy converters]
- **Primary Consumers (Common):** [Herbivores, grazers, insects]
- **Mesopredators & Omnivores (Moderate):** [Pack hunters, scavengers, mid-tier predators]
- **Apex Predators (Rare — Story Threats):** [1-2 top predators; myths, heraldry, idioms, encounters]
- **Detritivores / Decomposers:** [How dead biomass recycles]

## 5. Sensory Palette
- **Sounds:** [e.g., cicada chitter, wind through canyons, glacial groans]
- **Smells & Air:** [e.g., wet cedar, salt mist, alkali dust]
- **Visual Landmarks:** [e.g., red rock spires, bioluminescent lagoons, terraced valleys]

## 6. Material Culture & Survival
- **Architecture:** [Local materials: mudbrick, stone, timber, stilts, bone; climate defenses]
- **Clothing & Furnishings:** [Everyday wear, seasonal swaps, battle/ceremonial attire]
- **Tradable Resources:** [Metals, gems, dyes, furs, spices, timber, fisheries]
- **Local Hazards & Conditions:** [Parasites, altitude sickness, heatstroke, strange weather]
"""


# ---------------------------------------------------------------------------
# CLI ENTRY POINT
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Worldbuilding Climate, Ocean Currents, Winds, Rivers & Biomes CLI"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # currents
    p_cur = subparsers.add_parser("currents", help="Compute ocean currents, sea ice & ENSO rules")
    p_cur.add_argument("--spin", choices=["prograde", "retrograde"], default="prograde")
    p_cur.add_argument("--cells", type=int, choices=[1, 3, 5, 7], default=3)
    p_cur.add_argument("--season", choices=["summer", "winter"], default="summer")
    p_cur.add_argument("--tilt", type=float, default=23.5)
    p_cur.add_argument("--water-world", action="store_true")
    p_cur.add_argument("--tidally-locked", action="store_true")
    p_cur.add_argument("--no-enso-basin", action="store_true")

    # winds
    p_win = subparsers.add_parser("winds", help="Compute prevailing winds, pressure centers & mountain deflection")
    p_win.add_argument("--spin", choices=["prograde", "retrograde"], default="prograde")
    p_win.add_argument("--season", choices=["summer", "winter"], default="summer")
    p_win.add_argument("--tilt", type=float, default=23.5)
    p_win.add_argument("--wind-bearing", type=float, default=None, help="Wind direction in degrees (0-360)")
    p_win.add_argument("--mountain-axis", type=float, default=None, help="Mountain chain axis in degrees (0-360)")

    # koppen
    p_kop = subparsers.add_parser("koppen", help="Predict Koppen climate & biome for a region")
    p_kop.add_argument("--lat", type=float, required=True, help="Latitude (-90 to 90)")
    p_kop.add_argument("--elevation", type=float, default=100.0, help="Elevation in meters")
    p_kop.add_argument("--current", choices=["warm", "cold", "none"], default="none")
    p_kop.add_argument("--wind", choices=["onshore", "offshore", "parallel", "monsoon", "variable"], default="onshore")
    p_kop.add_argument("--rain-shadow", action="store_true")
    p_kop.add_argument("--continentality", choices=["coastal", "inland", "thin_continent", "island"], default="coastal")
    p_kop.add_argument("--monsoon-candidate", action="store_true")

    # river-trace
    p_riv = subparsers.add_parser("river-trace", help="Validate a river network JSON file")
    p_riv.add_argument("--input", required=True, help="Path to river network JSON")

    # validate-map
    p_map = subparsers.add_parser("validate-map", help="Audit a world JSON against all 9 geography facts")
    p_map.add_argument("--input", required=True, help="Path to world config JSON")

    # biome-scaffold
    p_bio = subparsers.add_parser("biome-scaffold", help="Generate a Markdown Biome & Culture Dossier")
    p_bio.add_argument("--name", required=True)
    p_bio.add_argument("--koppen", default="BWh")
    p_bio.add_argument("--elevation", type=float, default=200.0)
    p_bio.add_argument("--seasons", default="4 seasons (wet/dry or custom)")
    p_bio.add_argument("--water", default="scarce")

    args = parser.parse_args()

    if args.command == "currents":
        out = compute_ocean_currents(
            spin=args.spin,
            cells_per_hemisphere=args.cells,
            season_nh=args.season,
            axial_tilt_deg=args.tilt,
            water_world=args.water_world,
            tidally_locked=args.tidally_locked,
            equatorial_ocean_wide_and_landlocked=not args.no_enso_basin,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
    elif args.command == "winds":
        out = compute_prevailing_winds(
            spin=args.spin,
            season_nh=args.season,
            axial_tilt_deg=args.tilt,
            wind_bearing_deg=args.wind_bearing,
            mountain_axis_deg=args.mountain_axis,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
    elif args.command == "koppen":
        out = predict_koppen_climate(
            latitude_deg=args.lat,
            elevation_m=args.elevation,
            coastal_current=args.current,
            wind_regime=args.wind,
            rain_shadow=args.rain_shadow,
            continentality=args.continentality,
            monsoon_candidate=args.monsoon_candidate,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
    elif args.command == "river-trace":
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        out = validate_river_network(data)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        if not out["valid"]:
            sys.exit(1)
    elif args.command == "validate-map":
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        out = audit_world_map(data)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        if not out["summary"]["overall_pass"]:
            sys.exit(1)
    elif args.command == "biome-scaffold":
        print(
            scaffold_biome_dossier(
                name=args.name,
                koppen_code=args.koppen,
                elevation_m=args.elevation,
                seasons_pattern=args.seasons,
                water_regime=args.water,
            )
        )


if __name__ == "__main__":
    main()
