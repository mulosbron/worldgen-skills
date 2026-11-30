# Procedural Planet Pipeline Technical Specification

## 1. 3D Unit Sphere Mapping

Each 2:1 equirectangular pixel `(u, v)` (`u in [0, 1]`, `v in [0, 1]`):

- `lon = (u - 0.5) * 2 * pi` (`-180°` to `+180°`)
- `lat = (0.5 - v) * pi` (`+90°` to `-90°`)
- `x = cos(lat) * cos(lon)`
- `y = cos(lat) * sin(lon)`
- `z = sin(lat)`

## 2. Two-Stage Voronoi Plate Generation

1. **Major Plates (`N_major`, default 8):** Centers come from a Fibonacci sphere distribution + controlled random jitter.
2. **Boundary Detection:** Each point is assigned to the nearest major plate; pixels with a different plate ID in their 4-neighborhood form the boundary set `B`.
3. **Minor Plates (`N_minor`, default 10):** New centers are chosen only from `B` (keeping a minimum angular distance). The whole sphere is re-partitioned with `N_major + N_minor` centers.

## 3. Multi-Octave Noise (fBm) and Per-Plate Sampling

- Continuous 3D noise with 4+ octaves: `fBm(p) = sum_{i=0}^{k-1} (0.5^i) * noise(2^i * p + plate_offset)`
- Per-plate crust height:
  - Continental plate base: `+0.22`
  - Oceanic plate base: `-0.28`
- The plate base map is smoothed to give a natural continental shelf transition.

## 4. Tectonic Boundary Stress

Each plate `i` gets a random 3D tangential velocity vector `v_i` (or a rotation axis `omega_i` with velocity `v(p) = omega_i x p`):

- Boundary normal between neighboring points `p_a` (plate A) and `p_b` (plate B): `n = normalize(p_b - p_a)`
- Relative closing: `convergence = dot(v_a - v_b, n)`
  - `convergence > 0`: Convergent (mountain elevation + trench if ocean-continent)
  - `convergence < 0`: Divergent (ridge or rift valley)
- The raw stress map is smoothed with repeated box/Gaussian blur and added to terrain height.

## 5. Climate and Biome Matching

- `T_raw = solar_strength * cos(lat)^1.15 - lapse_rate * max(0, elevation - sea_level) + 0.08 * noise_T`
- `P_raw = 0.85 * exp(-(lat/0.35)^2) + 0.55 * exp(-((|lat| - 0.95)/0.38)^2) + 0.15 - desert_dip * exp(-((|lat| - 0.50)/0.20)^2)`
- Land cells are assigned to the nearest biome center in `(T, P)` space; sea cells with `T < freeze_threshold` become ice.
