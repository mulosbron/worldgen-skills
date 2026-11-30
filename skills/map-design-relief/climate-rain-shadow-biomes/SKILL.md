---
name: climate-rain-shadow-biomes
description: Rules for latitude climate zones, prevailing wind patterns, rain shadow effects, altitude cooling, 16-biome classification, and East-West biological/cultural diffusion. Use when mapping climates, placing deserts and forests, or designing regional ecosystems.
allowed-tools: map_design_tools
---

# Climate, Rain Shadow, and Biomes

Scientific heuristics for turning latitude, wind, elevation, and mountain barriers into coherent climate zones and ecosystems.

## When to Use

- Defining temperature bands and heat maps for a world
- Determining which side of a mountain range is lush vs. arid
- Selecting realistic biomes from polar ice sheets to tropical rainforests
- Modeling how crops, animals, diseases, and technology spread across continents

## Core Rules

### 1. Latitude and Temperature Bands

- Keep Earth-like axial tilt and planetary scale unless building an explicitly alien world.
- Average temperatures shift smoothly from hot near the equator (~25 C+) to freezing near the poles (~-50 C).
- **Altitude Lapse Rate**: Higher elevation means colder air. Equatorial highlands can host montane forests and alpine tundra.

### 2. Prevailing Winds and Rain Shadow

- Prevailing winds generally circulate clockwise in the Northern Hemisphere and counterclockwise in the Southern Hemisphere (trades blowing toward the equator in tropics, westerlies in mid-latitudes).
- **Windward Side**: Moist air from the ocean hits a mountain range, rises, cools, and dumps heavy rainfall, creating dense forests, jungles, and large rivers.
- **Leeward Side (Rain Shadow)**: Air descends the opposite slope stripped of moisture, creating dry plains, scrublands, steppes, or deserts (e.g., Cascades, Himalayas, Andes/Amazon).
- **Coastal vs. Inland Caveat**: Usually the ocean-facing side is wet, but prevailing wind direction governs the outcome (e.g., the eastern Amazon side of the Andes is wet while the Pacific coast is arid).

### 3. Desert and Forest Latitudes

- **30th Parallel Desert Belt**: Warm, dry descending air around ~30 degrees latitude creates deserts even without mountains if sufficiently inland (e.g., Sahara).
- **Forest Latitude Heuristic**:
  - 0 to 23 degrees: Tropical rainforests / jungles (where wet).
  - 23 to 45 degrees: Temperate broadleaf and mixed forests.
  - Above 45 degrees: Boreal / taiga evergreen coniferous forests.

### 4. The 16-Biome Matrix and Gradients

Consult `references/biome_catalog_16.json` or run `scripts/biome_and_rainshadow_engine.py` to map coordinates into the 16 core biomes (Polar Desert, Tundra, Alpine Tundra, Taiga, Montane Forest, Temperate Broadleaf Forest, Temperate Steppe, Dry/Cold Steppe, Arid Desert, Xeric Shrubland, Semi-Arid Shrubland, Mediterranean Mosaic, Savanna, Subtropical/Tropical Dry Forest, Subtropical Rainforest, Tropical Rainforest).

- **No Hard Biome Borders**: Blend regions using transition gradients (e.g., rainforest -> dry forest -> savanna -> xeric shrubland -> arid desert).

### 5. East-West Diffusion Rule

Plants, domesticated animals, diseases, human skin pigmentation, and agricultural technologies spread much faster **East-West** along similar latitudes (shared climate and day length) than **North-South** across harsh climate barriers. Trace your world's cradle of civilization outward along latitude bands first.

## Gotchas

- Never place lush rainforests on both sides of a high mountain barrier unless prevailing winds shift seasonally (monsoons) or magic intervenes.
- Avoid uniform biome monocultures for whole kingdoms; real nations span multiple transitional sub-biomes.
