---
name: hydrology-and-watersheds
description: Rules and validation logic for realistic rivers, watersheds, deltas, basins, and lakes on fantasy and physical maps. Use when placing rivers, fixing splitting or coast-to-coast waterways, designing lakes, or auditing hydrological realism.
allowed-tools: map_design_tools
---

# Hydrology and Watersheds

Hydrological rules ensuring water behaves according to gravity, topography, and precipitation across any fictional or physical relief map.

## When to Use

- Drawing river networks from mountains to coasts
- Placing lakes, inland seas, and deltas
- Reviewing a map for common water-related realism errors
- Simulating runoff asymmetry across mountain ranges

## Core Rules

1. **Rivers Always Flow Downhill**: Water originates at high elevation (mountain snowmelt, highland springs, or heavy rainfall) and follows the steepest path of least resistance toward lakes or oceans.
2. **Rivers Converge, They Do Not Split**: Tributaries join together like tree branches merging into a trunk as they descend. A river fork pointing downstream is almost always an error.
3. **Delta Exception**: Near a flat river mouth, heavy silt and sediment deposit into shifting islands, widening the mouth into distributaries. Use deltas sparingly near coasts, not inland.
4. **No Coast-to-Coast Rivers**: A waterway running from one sea to another is not a river; it is a strait or sea channel separating two distinct landmasses.
5. **Single Lake Outflow (or Zero)**: A lake drains through at most one outflow river at its single lowest rim point. Endorheic basins (e.g., the Caspian Sea) have zero outflows and balance inflow purely through evaporation.
6. **No Random Starts or Stops**: Rivers do not materialize in flat plains without a watershed or vanish mid-continent unless entering an arid sink, karst/underground system, or endorheic lake.
7. **Windward vs. Leeward Asymmetry**: Windward mountain slopes capture prevailing moisture and feed large, dense river systems; leeward slopes produce fewer, smaller streams.
8. **Erosion and Canyon Carving**: Persistent rivers can carve through rising plateaus over millions of years (e.g., Colorado River and Grand Canyon), creating deep gorges.
9. **Glacial Lakes**: In high-latitude post-Ice-Age regions, retreating glaciers carve pockmarked basins that fill with interconnected freshwater lakes.

## Validation Workflow

1. Trace every river from source to mouth and verify elevation decreases monotonically.
2. Check every junction to confirm branches merge downstream (convergent) rather than bifurcate (except coastal deltas).
3. Count outgoing rivers for every lake (must be 0 or 1).
4. Verify no river connects two ocean coastlines directly.
5. Run `scripts/map_realism_validator.py` on your map JSON spec to detect hydrological violations automatically.

## Gotchas

- Drawing meandering rivers defines the lowest points of your terrain; never place a river running across a mountain ridgeline.
- If a magical or cursed world features a backwards waterfall or coast-to-coast canal, document the lore reason explicitly so it reads as intentional worldbuilding rather than an oversight.
