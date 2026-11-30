---
name: climate-winds-currents-engine
description: Calculates wind belts, the Coriolis effect, ocean gyres (warm/cold/neutral currents), rain shadow, and biome distribution from a planet's latitude bands (30 degree intervals), axial tilt, rotation direction, and spin rate. Use when the user asks about map climate, prevailing winds, ocean currents, desert/rainforest placement, or the climate of a retrograde planet.
---

# Climate, Winds & Currents Engine

Once the tectonic map and continents are in place, build the planet's atmospheric wind belts, ocean current loops (gyres), and a rain-shadow-based climate/biome map.

## When to Use

- Adding wind directions and ocean currents to a continent and ocean map.
- Working out why deserts, rainforests, and temperate coasts form at particular latitudes.
- Adapting the wind system of a planet that spins backward or at a different speed than Earth.
- Applying the rain shadow effect of mountain ranges to a map.

## Workflow

### 1. Divide the Planet into 30° Latitude Bands

- Split the map from 90°N to 90°S into 6 main bands of 30 degrees (`0°`, `30°`, `60°`, `90°`).
- Run `scripts/wind_and_gyre_calculator.py` for automatic calculation and JSON output.

### 2. Place the Wind Belts (Earth-Like Rotation)

- **0° (Equator - ITCZ / Doldrums):** Low-pressure belt where the hemispheres meet; weak wind, high heat, heavy rain.
- **0° - 30° (Tropical Easterlies / Trades):** Blow east to west because of Coriolis; carry tropical storms and hurricanes.
- **30° (Subtropical Ridges / Horse Latitudes):** Cooled air sinks and forms high pressure; almost no rain (the main belt of great deserts).
- **30° - 60° (Westerlies):** Blow west to east; drive mid-latitude ocean currents.
- **60° (Polar Front):** Low-pressure, stormy belt where cold polar air meets warm air.
- **60° - 90° (Polar Easterlies):** Dry, very cold winds blowing from the poles toward the 60° front.

### 3. Apply Rotation Direction and Speed Modifiers

- **Retrograde Rotation:** All wind directions and the equatorial current reverse (tropical westerlies, mid-latitude easterlies, polar westerlies).
- **Slow Rotation (<0.5x Earth):** Cells poleward of the tropical easterlies disappear; the planet approaches one large circulation cell.
- **Fast Rotation (>2x Earth):** Wind belts in each hemisphere double in number and narrow.

### 4. Draw the Ocean Currents (Gyres)

1. Start with two **neutral** currents flowing west along the equator (east on a retrograde planet).
2. When a current hits a continent it turns away from the equator toward the pole; every current moving away from the equator is a **warm current**.
3. In the westerlies belt the current does not turn east right at 30° but around **40° - 45°**, where the wind is strong enough (neutral current).
4. When it hits the opposite continent it returns toward the equator; every current returning to the equator is a **cold current** and dries the coast.
5. In the **45° - 75°** belt the gyre rotation flips relative to the previous belt, closing all ocean loops.
6. Small islands feel current temperature differences largely uniformly; judge them by the dominant surrounding climate.

### 5. Rain Shadow and Biome Matching

- On the **windward** slope, where the prevailing wind brings ocean moisture against a range, air rises, cools, and drops heavy rain (dense forest/rainforest).
- Dry air that crosses the range cannot rain on the **leeward** slope, creating arid land or desert.
- Combine temperature (latitude + axial tilt + altitude lapse) and precipitation (Hadley desert dip + rain shadow) for a Whittaker-like biome assignment; form polar ice on seas below the freezing threshold.

See `references/wind-gyre-rules.md` for detailed latitude and rotation rules.

## Gotchas

- Assuming currents turn east abruptly at 30° (wind momentum puts the turn around 40°-45°).
- Telling warm and cold currents apart by latitude instead of direction (rule: away from the equator = warm, toward the equator = cold, east-west = neutral).
- Ignoring the lapse rate and leaving mountain peaks in the same biome as the surrounding plain.
