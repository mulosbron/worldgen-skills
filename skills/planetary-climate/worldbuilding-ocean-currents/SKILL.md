---
name: worldbuilding-ocean-currents
description: Construct seasonal surface ocean currents, gyres, sea ice extents, and ENSO climate oscillations for Earth-like or exotic fantasy planets. Use when mapping warm/cold/neutral currents, shipping lanes, fishing hotspots, coral reefs, sea ice blocking, or retrograde, multi-cell, water-world, and tidally locked oceans.
---
# Worldbuilding Ocean Currents

Map physically coherent, closed-loop surface ocean gyres for Northern Hemisphere (NH) Summer and NH Winter, then layer sea ice and ENSO oscillations to drive downstream wind, climate, shipping, and ecology systems.

## When to Use

- Drawing warm, cold, and neutral surface ocean currents on a planetary map
- Adapting currents for retrograde spin, 1/3/5/7 atmospheric cells, water worlds, or tidally locked planets
- Mapping seasonal sea ice margins and current blocking
- Locating ENSO (El Nino / La Nina) dipoles, coastal upwelling fisheries, coral reefs, and sailing routes

## Steps

### 1. Compute Planetary Current Parameters

Run the deterministic current engine first to lock in turning latitudes, gyre spin directions, sea ice bands, and ENSO rules:

```bash
python3 tools/world_climate_cli.py currents --spin prograde --cells 3 --season summer --tilt 23.5
```

For exotic planets, adjust `--spin retrograde`, `--cells 1|3|5|7`, `--water-world`, or `--tidally-locked`.

### 2. Mark the Seasonal ITCZ Baseline

Before drawing currents, sketch the seasonal Intertropical Convergence Zone (ITCZ) in blue:

- Keep it close to the equator over open oceans (~5 deg into the summer hemisphere, adjusted for axial tilt).
- Pull it further poleward over expansive warm landmasses, while bending it away from cold tall mountain ranges.

### 3. Draw Closed-Loop Ocean Gyres (Color-Coded by Heat Transfer)

Use three colors: **Black (neutral, east-west)**, **Red (warm, moving poleward)**, and **Blue (cold, moving equatorward)**. Remember: currents deflect at the **continental shelf** (including submerged crust), not just the visible coast, and bypass minor coastal bays.

1. **Equatorial Countercurrent (Black, thin):** Draw eastward along the ITCZ in each ocean. Stop offshore at perpendicular continental shelves; run slightly along shallow-angle shelves.
2. **Westward Equatorial Currents (Black, thick):** Where the countercurrent hits continental shelf, split tightly poleward (5 to 10 deg away) and run westward across the ocean until hitting the opposite shelf.
3. **Subtropical Warm Currents (Red):** Where westward equatorial currents hit a shelf, run warm currents poleward along the coast (often hundreds of kilometers offshore) up to ~30 deg.
4. **Mid-Latitude Crossing (Red, poleward slant):** Between 40 and 50 deg (closer to 50 in summer hemisphere, closer to 40 in winter hemisphere), westerlies push the current eastward across the ocean with a gentle poleward slant.
5. **Cold Return Currents (Blue):** When the crossing current hits the eastern continental shelf, split equatorward (cold blue) to close the subtropical gyre, and poleward (warm red) to start the subpolar gyre. If a large landmass sits within ~50 deg latitude of a major crossing current, peel a cold branch down to meet it.
6. **Subpolar Gyres (Red -> Blue):** Run warm currents along shelves to 70-80 deg (more equatorward in summer, more poleward in winter), let polar easterlies send them westward across the ocean, then close loops in blue.
7. **Open-Pole Circumpolar Current (Black):** If an open ocean covers a pole, draw a neutral westward circumpolar current.
8. **Verify Gears:** Adjacent gyres must interlock like gears (alternating clockwise and counterclockwise) with no dead-end water sinks.

### 4. Layer Seasonal Sea Ice

Sea ice forms where sea temperatures stay below -2 C and blocks surface currents like a continental shelf:

- Place bulk sea ice between 70 and 80 deg (closer to 80 in summer, closer to 70 in winter).
- Carve cutaways where warm poleward currents eat into the ice margin.
- Optional: thin coastal sea ice tongues can extend down to ~45 deg along eastern cold-current coasts (minimal blocking effect).
- Trim any currents blocked by the seasonal sea ice sheet. Repeat Steps 2-4 for NH Winter.

### 5. Locate ENSO Dipoles, Trade Lanes, and Marine Ecology

- **ENSO (Walker Circulation):** Place on the widest equatorial ocean bounded by land on east and west (small basins are too narrow). Every 3-5 years, the system swings between **La Nina** (stronger trades: wet/floods in west, drought in east) and **El Nino** (weak trades: wet/floods in east, drought in west). Directions flip on retrograde planets.
- **Sailing routes:** Currents act as highways or roadblocks. Societies either sail downwind/with currents for speed, or sail upwind (Polynesian strategy) for guaranteed fast return trips.
- **Ecology:** Cold coastal currents bring nutrient-rich upwelling (major fishing hotspots) and dry coasts; warm tropical currents foster coral reefs and wet coasts.

Consult `references/planetary-current-variants.md` for non-Earth setups and `assets/blender-layer-setup.md` for the 6-layer transparent Blender Texture Paint workflow.

## Gotchas

- Never leave an open-ended current; water must circulate in closed interlocking gyres.
- Minor bays do not get major gyres; they inherit the temperature properties of the major current flowing offshore.
- Do not place strong ENSO dipoles in small, cramped equatorial seas.
