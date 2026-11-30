---
name: worldbuilding-biomes-and-ecology
description: Build story-driven fantasy biomes, food webs, biomass pyramids, seasonal adaptations, sensory details, and material culture (architecture, clothing, mounts, trade goods) without falling into worldbuilder's disease. Use when fleshing out a specific desert, forest, swamp, tundra, or fantasy biome into an authentic setting for stories or RPGs.
---
# Worldbuilding Biomes and Ecology

Turn climate zones into distinct, story-rich biomes that shape travel, survival, ecosystems, architecture, clothing, and culture without getting bogged down in endless scientific minutiae.

## When to Use

- Upgrading generic locations ("another castle", "another forest") into distinctive regional biomes
- Designing coherent food chains and biomass pyramids (producers to apex predators)
- Deriving architecture, mounts, clothing, trade goods, and idioms directly from environment and resources
- Creating magical or sci-fi biomes (crystal deserts, floating islands, six-season lands) that still feel internally logical

## Steps

### 1. Define Landscape and Water Regime

Start with two story-shaping fundamentals before deep geology:

- **Relief & Altitude:** Steep ravines, rolling hills, sharp cliffs, or flat basins. Determines travel difficulty, vehicles, and preferred mounts.
- **Water Situation:** Too much (swamps -> stilts, boats, canal engineering), too little (deserts -> cisterns, oasis politics), balanced, or chemically extreme (acidic/alkaline). Determines agriculture and daily survival struggles.

### 2. Set Climate Variance and Seasons

What matters most for storytelling is **seasonal variance** (how wildly temperature and rainfall swing across the year):

- Choose a seasonal calendar: standard 4 seasons, 6 seasons (Hindu calendar model), monsoon/dry cycle, or magical/orbital cycles.
- High variance forces dramatic biological and cultural shifts: hibernation (winter), aestivation (summer), shedding fur/skin, seasonal migrations, and swapping summer linens for winter furs and rugs.
- Add recurring environmental hooks: extreme tides, annual flooding, or windy seasons carrying nutrient-rich dust.

### 3. Build a Complete Biomass Pyramid (No Gaping Holes)

Keep ecology believable with a balanced four-tier pyramid:

1. **Producers (Abundant):** Plants, algae, trees, grasses, or magic/radiation/thermal energy converters.
2. **Primary Consumers (Common):** Herbivores, grazers, insects.
3. **Mesopredators & Omnivores (Moderate):** Mid-tier hunters and omnivores bridging the web.
4. **Apex Predators (Rare):** Top-of-chain threats (lions, polar bears, dragons, mimics) with no natural predators. Turn apex predators into **myths, heraldry, idioms, trophies, and story encounters**.
5. **Detritivores:** Decomposers that close the loop.

### 4. Extract Sensory Details and Material Culture

Every biome provides specific raw materials and hazards that dictate daily life:

- **Architecture:** Mudbrick, stone, timber, stilts, giant bones, or local resins. Decide the emotional tone (wondrous, grim, whimsical, sinister).
- **Clothing & Furnishings:** Everyday fabrics, battle gear, seasonal swaps, and ceremonial ornaments.
- **Tradable Goods:** Metals, gems, dyes, furs, spices, wool, silks, glass, timber, or rare alchemy ingredients.
- **Sensory Palette & Hazards:** Distinct sounds (swamp frogs, cicadas, wind), smells, local parasites/medical conditions, and atmospheric phenomena (creepy fog, magical storms).

### 5. Generate a Biome Dossier

Scaffold a ready-to-fill Markdown dossier with the CLI tool:

```bash
python3 tools/world_climate_cli.py biome-scaffold --name "Siden Mashada Desert" --koppen BWh --elevation 350 --seasons "Dry/Scorching" --water scarce
```

## Gotchas

- Never leave gaping holes in the biomass pyramid (e.g., giant apex predators with nothing to eat), or readers will question how the biome functions instead of focusing on the story.
- Do not write full encyclopedias for every minor critter; use a tight bulleted list for background flora/fauna and reserve full profiles for story-critical species.
- Keep biome, resources, and culture causally linked so locations never feel interchangeable.
