---
name: worldbuilding-prevailing-winds
description: Map realistic landmass-disrupted seasonal prevailing winds, anticyclonic high-pressure spirals, ITCZ shifts, low-pressure convergence fronts, and mountain-range wind deflection. Use when moving beyond idealized latitude wind arrows to draw NH Summer and NH Winter global wind patterns on a fantasy planet.
---
# Worldbuilding Prevailing Winds

Build realistic seasonal wind patterns (NH Summer and NH Winter) by placing high-pressure anticyclones, spiraling winds outward under Coriolis deflection, handling cross-equatorial reversals, and marking low-pressure convergence fronts.

## When to Use

- Mapping prevailing winds after ocean currents and sea ice are in place
- Placing oceanic subtropical highs, winter continental highs, and polar highs
- Resolving how mountain ranges lift or deflect incoming winds
- Drawing mid-latitude and polar convergence fronts to predict rainfall zones

## Steps

### 1. Compute Seasonal Pressure Centers and Angles

Run the wind helper to get exact seasonal latitudes, anticyclone rotations, and optional mountain-deflection geometry:

```bash
python3 tools/world_climate_cli.py winds --spin prograde --season summer --wind-bearing 240 --mountain-axis 160
```

### 2. Place High-Pressure Centers (Dry Zones)

Overlay your seasonal ocean currents map:

1. **Subtropical Highs (Oceanic):** Place in oceans, biased toward **cold coastal currents**. Center around **35 deg** in the summer hemisphere and **25 deg** in the winter hemisphere.
2. **Winter Continental Highs:** Because land heats and cools faster than water, place high-pressure cells over large **winter-hemisphere landmasses**, roughly inland and skewed toward cold plateaus or cold coasts (can sit further poleward than oceanic highs). Skip small peninsulas flanked by warm currents.
3. **Polar Highs:** Place on the poles (best drawn on a 3D globe to avoid 2D distortion). Skew toward cold elevated polar plateaus and make the winter polar high larger/stronger.

### 3. Spiral Out Anticyclones and Trade Winds

Winds always blow from **high pressure to low pressure**, deflected into spirals by planetary rotation (prograde: **clockwise in NH**, **counterclockwise in SH**; reverse for retrograde):

1. **Trade Winds (Tropical Easterlies):** Spiral winds out of the eastern/equatorward flanks of subtropical highs and curve them westward into the **ITCZ** (not the geographic equator).
2. **Cross-Equatorial Coriolis Flip:** When the ITCZ sits wholly inside the summer hemisphere, winter-hemisphere winds crossing the equator sharply bend in the opposite direction as Coriolis flips sign.
3. **Elliptical Expansion:** Continue spiraling winds outward from every high-pressure cell, keeping spirals **elliptical east-to-west** rather than stretched north-south.

### 4. Apply Mountain Deflection Rules

Use the block-of-wood-in-a-stream rule wherever winds meet major mountain chains:

- **Perpendicular impact (>= 55 deg incidence):** Air piles up and flows **up and over** the range, producing heavy windward precipitation and a strong leeward rain shadow.
- **Shallow-angle impact (<= 35 deg incidence):** The ridge **deviates and corrals** the wind parallel to the mountain chain.

### 5. Draw Convergence Fronts (Wet Zones)

Winds from two high-pressure cells cannot flow into each other. Wherever expanding anticyclone spirals collide, draw a **low-pressure front** (wet):

- **Mid-latitude fronts:** Form between subtropical highs, biased toward the western cell, slanted **equatorward in the west** and **poleward in the east**.
- **Polar fronts:** Lie between **60 and 70 deg** (closer to 70 in summer, closer to 60 in winter), where polar easterlies meet mid-latitude westerlies.

Repeat Steps 2-5 for the opposite season (NH Winter).

## Gotchas

- Never feed trade winds into the geometric equator if the seasonal ITCZ has shifted poleward over summer continents.
- Avoid drawing perfectly regular, cookie-cutter spirals; large landmasses, cold currents, and mountain corridors naturally distort fronts.
- Check 2D map edges (antimeridian seams) on a 3D globe so spirals and polar cells connect seamlessly.
