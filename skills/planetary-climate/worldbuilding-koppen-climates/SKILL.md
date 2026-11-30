---
name: worldbuilding-koppen-climates
description: Classify and place Koppen climate zones (tropical rainforest, monsoon, savanna, hot desert, hot steppe, temperate forests, taiga, tundra, ice cap) using latitude, ocean currents, prevailing winds, rain shadows, continentality, and altitude. Use when turning wind and ocean current maps into realistic climate zones and biomes.
---
# Worldbuilding Koppen Climates

Translate your terrain, ocean current, and prevailing wind maps into physically consistent Koppen climate zones and biomes across the Hadley, Ferrel, and Polar cells.

## When to Use

- Placing tropical rainforests (`Af`), monsoons (`Am`), savannas (`Aw`), hot deserts (`BWh`), and hot steppes (`BSh`) in the Hadley cell
- Extending climate placement poleward into temperate deciduous/evergreen forests, taiga (`Dfc`), tundra (`ET`), and ice caps (`EF`)
- Applying rain shadows, warm/cold coastal currents, continentality, and monsoon wind reversals
- Checking climate plausibility for a specific latitude, elevation, and wind/current combination

## Steps

### 1. Mask Tall Mountains First

Ignore areas above **~800 m** elevation while placing base lowland Koppen zones. Layer vertical altitudinal cooling and mountain micro-biomes back in afterward.

### 2. Score Relative Precipitation and Temperature

- **High precipitation:** Low-pressure belts (ITCZ, polar front), onshore prevailing winds, warm coastal currents, windward mountain slopes (orographic lift).
- **Low precipitation:** High-pressure ridges (subtropical highs, polar highs), offshore or coast-parallel winds, cold coastal currents, continental interiors, leeward rain shadows.
- **Temperature:** High near equator and summer continental interiors; low toward poles, along cold coasts, and at high elevation. Inland regions suffer much larger seasonal temperature swings than moderated coasts.

### 3. Place Hadley Cell Zones (0 to 35 deg)

1. **Tropical Rainforest (`Af`, 0 to 10 deg):** Low-lying hot, year-round wet zones (dense canopy, poor soil, peak biodiversity). Center in equatorial interiors and fade to coasts, shifting away from rain shadows and cold currents, and extending slightly poleward along warm currents + onshore winds.
2. **Tropical Savanna (`Aw`, out to 15-20 deg):** Hot wet summers and long dry winters (tall grasses, scattered trees, droughts). Place outside rainforests; extend poleward to **25-30 deg** where warm currents keep coasts too wet for deserts. Thin peninsulas/islands can be savanna on both sides.
3. **Hot Desert (`BWh`, 10 to 30 deg):** Poleward half of Hadley cell in low-lying continental interiors, cold-current west coasts, offshore-wind regions, and rain shadows. On thin continents, deserts are milder and subject to heavy coastal fog.
4. **Hot Steppe (`BSh`, 10 to 35 deg):** Thin semi-arid transition band wrapping deserts and filling gaps where neither savanna nor desert fits.
5. **Tropical Monsoon (`Am`, 5 to 15-20 deg):** Thin transition strip between rainforests and savannas and along onshore-wind coasts. **Monsoon Rule of Thumb:** Large continents occupying the 30 deg line north/south of a large equatorial ocean undergo seasonal wind reversal (hot wet onshore monsoon vs. cool dry offshore season).

### 4. Extend Poleward (35 to 90 deg)

- **Temperate Forests (35 to 50 deg):** Balanced year-round rain; deciduous forests in four-season mid-latitudes and towering evergreen conifer rainforests along cool, rainy warm-current onshore coasts. Rain shadows and interiors produce cold steppes (`BSk`) or cold deserts (`BWk`, Gobi-style).
- **Taiga / Boreal (`Dfc`, 50 to 62 deg):** Rising moist air near polar front; long dark snowy winters, tall thin evergreens, camouflaged wildlife.
- **Tundra (`ET`, 62 to 72 deg):** Cold dry air, permafrost, moss and shrubs, treeless.
- **Ice Caps (`EF`, 72 to 90 deg):** Frozen deserts with minimal precipitation.

### 5. Run the Automated Climate Predictor

Test any region's coordinates and modifiers directly:

```bash
python3 tools/world_climate_cli.py koppen --lat 22 --elevation 150 --current cold --wind offshore --rain-shadow
```

Read `references/koppen-placement-matrix.md` for the full lookup matrix and tidally locked moon climate notes.

## Gotchas

- Never place a rainforest inside a rain shadow or on a cold-current offshore coast unless you explicitly add a magical or volcanic/geothermal explanation.
- Do not forget monsoon reversal along massive 30-degree continents bordering wide equatorial oceans.
- For tidally locked moons or planets without Coriolis winds, drive weather via day-to-night thermal circulation (wet windy dawn/day, twilight fog/mist, arid dust storms as air cools).
