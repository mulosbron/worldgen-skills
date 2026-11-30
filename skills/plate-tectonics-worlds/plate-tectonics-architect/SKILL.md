---
name: plate-tectonics-architect
description: Designs scientifically grounded plate tectonics for fantasy or sci-fi planets, including continental/oceanic crust, 7 boundary subtypes, triple junction validation, volcanic hotspots, and ancient tectonics (paleo-orogeny). Use when the user wants plate tectonics for a map, continent placement, mountain/trench/island arc formation, hotspots, or to retrofit tectonics onto an existing map.
---

# Plate Tectonics Architect

Divides a planet's surface into tectonic plates using 3D globe logic, sets crust types and motion directions, and produces realistic mountain ranges, trenches, rift valleys, and island arcs.

## When to Use

- Designing from scratch the plates of an Earth-like planet or one with a different water ratio.
- Fitting the mountains and islands of an existing fantasy map to tectonic logic (reverse tectonics).
- Checking which landform (mountain, volcano, trench, rift valley, fault line) forms at which plate boundary.
- Creating a quick, consistent continent draft for tabletop RPG/D&D campaigns.

## Workflow

### 1. Planet Prerequisites and Concept

- For tectonic activity, give the planet a cold/solid **lithosphere** over a hot/ductile **asthenosphere**. Liquid surface water lubricates and speeds plate motion.
- To avoid an Earth clone, settle the starting concept (e.g. a northern supercontinent starting to break up, an 85% water ocean planet, or only a quarter globe / Quadrosphere for an age of exploration).

### 2. Globe-Compatible 2:1 Equirectangular Grid

- Start the map at a 2:1 aspect ratio on a 12x6 grid (each square 30 degrees). Run `scripts/map_grid_overlay.py` for a template.
- Make the left and right map edges join seamlessly (wrapping).
- Account for horizontal stretching near the poles; suggest checking on a 3D globe with tools such as GPlates or Experilous.

### 3. Plate Count and the Triple Junction Rule

- For reference, Earth has 7-8 major, ~10 minor, and many microplates. Plan 15-30 plates in total depending on planet age.
- **Critical Rule:** Never let more than 3 plates meet at a point. Every junction must be a single line, T, or Y; X-shaped four-way crossings are forbidden.
- Run `scripts/triple_junction_validator.py` to validate the plate network.

### 4. Assign Crust Types (Continental vs. Oceanic)

- **Continental crust (felsic):** Thick and low density (silicon, oxygen, aluminum). Very old and almost never destroyed; like thick softwood floating high on water.
- **Oceanic crust (mafic):** Thin and dense (magnesium, iron). Young (<200 million years) because it continually sinks into the mantle and is renewed.
- If most of the surface will be water (Earth ~70%, ocean world ~85%), make the largest plates oceanic (like the Pacific). Continental plates mostly carry land, oceanic plates mostly sea.

### 5. Motion Vectors and Rotation

- First set the planet's main mid-ocean ridge (where two large plates pull apart) and arrange the other plates around it.
- As a quick RPG/improvised method, roll a D12 clock direction (or D8 compass) for each plate (`scripts/d12_tectonic_roller.py`).
- Plates do not only slide in straight lines; they **rotate** on the sphere. Different interaction types along one boundary can be explained by consistent rotation.

### 6. Derive Boundary Subtypes and Landforms

- Classify each boundary segment by the two plates' crust types and relative motion. See `references/boundary-matrix.md` for the full table and run `scripts/plate_boundary_classifier.py` for automatic classification.
- Expect earthquakes at every boundary; the strongest occur at **convergent** boundaries.

### 7. Islands, Hotspots, and Ancient Tectonics

- **Hotspots:** Independent of plate boundaries. As an oceanic plate passes over a hotspot it forms a young-to-old volcanic island chain and eventually sinking atolls (Hawaii). Under a continent it forms giant calderas (Yellowstone).
- **Ancient Tectonics (Paleo-orogeny):** Interior ranges far from active boundaries (like the Appalachians) are remnants of collisions hundreds of millions of years ago. If a range you love for the story does not match a boundary, justify it as ancient tectonics.
- **Reverse Tectonics (Existing Maps):** If mountains and islands are already drawn, draw plate boundaries through the existing ranges afterward, clean up X-crossings, and add informed island arcs in the gaps this creates.

## Gotchas

- Crossing plate lines in an X like cracked glass (physically unstable; convert to T/Y junctions).
- Drawing continent borders identical to plate borders (continental plates also include the shelf and surrounding shallow seas).
- Believing polar plates on the 2D map are really huge (equirectangular projection widens the poles artificially).
- Forgetting hotspots and coastal islands (they are among the details that add the most credibility).
