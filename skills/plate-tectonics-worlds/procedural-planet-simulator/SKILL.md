---
name: procedural-planet-simulator
description: Implements a procedural planet algorithm on a spherical mesh or 2:1 equirectangular grid with Voronoi tectonic plates (major plates + minor plates born only on edges), multi-octave Perlin/value noise continents, boundary stress mountain ranges, latitude/tilt/altitude temperature, a Hadley rainfall curve, and a Whittaker biome map. Use when the user wants procedural planet generation, map/continent/biome simulation in code, or a generated map image.
---

# Procedural Planet Simulator

Algorithmically generates an Earth-like planet, from tectonic plates to elevation, from temperature and rainfall to biomes and polar ice.

## When to Use

- Generating random but geologically consistent planet maps in code.
- Designing a procedural planet pipeline for a game engine (Unity/Unreal/Godot) or Python.
- Producing 2:1 equirectangular plate, elevation, biome, and wind maps for fast prototyping.

## Workflow (6-Stage Pipeline)

Run `scripts/procedural_planet_gen.py` directly as a working reference, or use `references/pipeline-spec.md` to port it to a game engine.

### 1. Sphere / Space Representation

- In a 3D engine use a cube-sphere: normalize every point on a cube surface to equal distance from the center to get a sphere that can be split into chunks.
- For 2D maps convert each pixel's `(lon, lat)` to a 3D unit sphere vector `(x, y, z) = (cos(lat)*cos(lon), cos(lat)*sin(lon), sin(lat))`; this removes polar distortion and the left-right seam.

### 2. Voronoi Tectonic Plates (Edge-Constrained Minor Plates)

- First create `N_major` (e.g. 7-8) major plate centers (fairly even on the sphere + slight jitter) and assign every point to the nearest one.
- **Critical Rule:** Place minor plates (`N_minor`, e.g. 8-12) not randomly but **only on boundary (edge) points of major plates**, then reassign nearest centers. Otherwise minor plates get stuck inside major plates like unrealistic islets.

### 3. Continents with Multi-Octave Noise (fBm)

- Use smooth 3D gradient/Perlin/value noise instead of white noise and stack at least 4 octaves (each with higher frequency and lower amplitude).
- Sample a different region of the noise for each plate and add a continental/oceanic base offset; apply edge smoothing so plate borders do not form hard steps.
- Adjust the sea level threshold (water cutoff) to move easily between a water planet (85%) and an arid one.

### 4. Tectonic Boundary Stress and Mountains

- Give each plate a 3D tangential velocity vector.
- Where neighboring pixels belong to different plates, compute the relative closing speed along the boundary normal:
  - **Convergent (positive stress):** Add mountain elevation (continental-continental highest; oceanic-continental coastal range + trench).
  - **Divergent (negative stress):** Add a mid-ocean ridge or a continental rift valley.
  - **Transform:** Keep elevation change minimal.
- Apply Gaussian/box smoothing to the stress field and add it to the base terrain elevation.

### 5. Temperature and Precipitation Simulation

- **Temperature:** Cosine of latitude (hot equator, cold poles) + axial tilt (e.g. 23.5°) + solar strength multiplier + slight noise - altitude lapse rate.
- **Precipitation:** High humidity at the equator -> sharp desert dip in the 25°-35° subtropical belt -> rise again at 50°-60° mid-latitudes -> drying at the poles. Add a rain shadow reduction behind mountains based on the prevailing wind.

### 6. Whittaker Biome Matching and Polar Ice

- Match each land point's `(temperature, precipitation)` pair to prototypes in 2D biome space (Polar/Glacier, Tundra, Taiga, Steppe, Temperate Forest, Desert, Savanna, Tropical Rainforest) by Euclidean distance.
- Mark ocean cells below the freezing threshold as sea ice / polar cap.

## Gotchas

- Measuring Voronoi distance on the 2D plane (creates a left-right seam and polar distortion; always measure Euclidean/cosine distance on the 3D unit sphere).
- Placing minor plates deep inside major plates (on real Earth they sit on major plate boundaries).
- Adding boundary stress to height without smoothing (produces razor-like artificial walls).
