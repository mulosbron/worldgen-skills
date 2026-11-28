---
name: pcg-algorithms
description: >-
  Engine-agnostic procedural content generation (PCG) algorithms and
  architectural patterns for any 2D/3D engine (Godot, Unity, Unreal,
  GameMaker, Web/JS, Bevy/Rust, C++): Spelunky-style random-walker chunks,
  rectangular and organic room-corridor dungeons, physics/relaxation-separated
  Prim's MST dungeons with loop reconnections, cellular automata caverns and
  foliage, GPU shader world maps (2D->3D domain warp, Whittaker biomes,
  mipmap-blurred rivers, Sobel outlines), infinite sector streaming with
  stratified blue noise, concentric layered generation, delta persistence,
  composable procedural weapons/modifiers, and step-by-step debug
  visualization. Use alongside worldgen-sites, worldgen-biomes,
  worldgen-caves, worldgen-terrain, and worldgen-presentation.
---

# Engine-Agnostic PCG Algorithms Reference

Portable procedural content generation (PCG) algorithms and architectural patterns usable across **Godot 4, Unity, Unreal, GameMaker, Web/JS, Bevy/Rust, and custom C++ engines**. Concepts and parameter defaults are distilled from classic PCG practice and GDQuest's MIT-licensed PCG demos (`godot-4-procedural-generation`). Use this as an algorithm reference alongside `worldgen-sites`, `worldgen-biomes`, `worldgen-caves`, `worldgen-terrain`, and `worldgen-presentation`.

## Algorithm Selection & Engine Mapping

| Need | Pattern | Abstract Primitives | Godot 4 | Unity | Unreal | Web / Custom |
|---|---|---|---|---|---|---|
| Platformer critical path + authored rooms | Random Walker + Chunks | 2D Grid, Weighted Walk, Autotile | `TileMapLayer` + `set_cells_terrain_connect` | `Tilemap` + `RuleTile` | `UPaperTileMapComponent` | 2D chunk array + bitmask |
| Simple rectangular & organic dungeons | Basic / Organic Room-Corridor | AABB (`Rect`), Polygon Rasterizer | `Rect2`, `Geometry2D.is_point_in_polygon` | `RectInt`, raycast PnP | `FBox2D`, 2D cross-product PnP | `AABB` + winding-number PnP |
| Varied non-overlapping rooms + graph | Physics/Relaxation MST | Separation Solver, Prim's MST Graph | `RigidBody2D` + `AStar2D` | `Rigidbody2D` / steering + graph | Physics overlap / separation + graph | Impulse separation + MST |
| Organic caves, ruins & foliage | Cellular Automata | `Grid<enum>`, 8 Moore Neighbors | `Dictionary[Vector2i, int]` + `TileMapLayer` | `NativeArray<byte>` + `Tilemap` | `TArray<uint8>` + `InstancedStaticMesh` | `Uint8Array` + Canvas/WebGL |
| Continents, biomes, rivers, outlines | GPU Shader World Map | `R32F` Texture, LUT, Fragment Shader | `Image.FORMAT_RF` + `.gdshader` | `Texture2D (RFloat)` + HLSL | `UTexture2D (PF_R32_FLOAT)` + Material/HLSL | `DataTexture (FloatType)` + GLSL |
| Infinite 2D/3D sectors + player edits | Sector Streaming + Concentric Layers | Sector Hash Map, Sliding Bounds, Delta Map | `WorldGenerator` + `String.hash()` | Chunk `Dictionary<int2, Sector>` | World Partition / custom chunk map | `Map<string, Sector>` + xxHash |
| Emergent procedural weapons/skills | Composable Emitters & Modifiers | Hardpoints, Motion Stack, Event Hooks | `PackedScene` + duplicated `Resource` | Prefabs + `ScriptableObject` clones | ActorComponents + DataAssets | ECS components / closure stack |

---

## Pattern 1 — Spelunky Random Walker + Handcrafted Chunks

Guarantee an unobstructed critical path from top to bottom while preserving hand-authored room readability, then backfill side rooms.

```text
STEP = [LEFT, LEFT, RIGHT, RIGHT, DOWN]   # horizontal bias: 80% H, 20% V

state.pos = (rand_int(0, grid_w - 1), 0)
while state.pos.y < grid_h:
    if prev_room.bottom_closed and next_dir == DOWN:
        # Upgrade previous room so the player is not blocked from dropping down
        prev_room.type = OPEN_4WAY if down_streak >= 2 else rand_choice(BOTTOM_OPEN_TYPES)

    room_type = OPEN_TOP_LR if next_dir == DOWN else rand_choice(ALL_ROOM_TYPES)
    empty_cells.remove(state.pos)
    path.append({ pos: state.pos, type: room_type, is_start: path.empty() })

    # Pick next_dir from STEP; forbid horizontal backtracking and clamp at x == 0 / grid_w - 1
    next_dir = choose_non_backtracking_step(state.pos, prev_dir, STEP)
    down_streak = (down_streak + 1) if next_dir == DOWN else 0
    state.pos += next_dir

stamp_border_walls()
for cell in path:       stamp_authored_chunk(cell.pos, cell.type, cell.is_start)
for cell in empty_cells: stamp_authored_chunk(cell, rand_choice(ALL_ROOM_TYPES), false)
run_autotile_pass()
```

- **Authored chunk contract**: Each template room defines solid tiles, hazard tiles (e.g., optional spikes), and spawn markers (`player` only when `is_start`, `enemy` only when `not is_start`).

---

## Pattern 2 — Basic & Organic Room-Corridor Dungeons

Place non-overlapping `Rect` rooms and connect consecutive centers with L-shaped corridors (`X` then `Y`, or `Y` then `X`, chosen randomly).

- **Organic room carving inside a `Rect`**:
  1. Partition the `Rect` into 4 inner edge strips (`margin = rect.size / 8`).
  2. Sample `1–2` random vertices inside each edge strip, sorted clockwise along that edge (`x` ascending on top, `y` ascending on right, `x` descending on bottom, `y` descending on left).
  3. Keep integer grid cells inside `rect` that pass a 2D **point-in-polygon** test against the resulting polygon.

---

## Pattern 3 — Physics / Relaxation-Separated MST Dungeons

Spread randomized rooms without overlaps using either a 2D physics solver or iterative repulsion, select main rooms above average area, and connect them via **Prim's Minimum Spanning Tree** plus sparse loop edges.

```text
# 1. Uniform random point inside an ellipse (width, height):
function sample_ellipse(rng, width, height):
    t = 2 * PI * rng.float()
    u = rng.float() + rng.float()
    r = (2 - u) if u > 1 else u
    return Vec2(r * width * cos(t), r * height * sin(t))

# 2. Spawn N rooms with randomized sizes, run physics/separation until settled.
# 3. Filter main_rooms where room.size >= mean_room_size.

# 4. Prim's MST on main_rooms centers:
function build_mst(points):
    tree = Graph()
    tree.add_node(points.pop_back())
    while not points.empty():
        best_a, best_b, best_d = null, null, INF
        for a in tree.nodes():
            for b in points:
                d = distance(a, b)
                if d < best_d:
                    best_a, best_b, best_d = a, b, d
        tree.add_node(best_b)
        tree.connect(best_a, best_b)
        points.erase(best_b)
    return tree

# 5. Reconnect extra edges to reduce backtracking:
for (u, v) in all_pairs(tree.nodes()):
    if u != v and not tree.connected(u, v) and rng.float() < reconnection_factor:  # ~0.025
        tree.connect(u, v)
```

---

## Pattern 4 — Cellular Automata Caverns & Foliage

Evolve a 2D grid over `step_count` synchronous passes using the **8 Moore neighbors** (`N, S, E, W` + 4 diagonals). Always read from `current_grid` and write to `next_grid`.

- **Cavern carving defaults**:
  - `grid_size = 80x45`, `wall_chance = 0.50`, `wall_conversion = 4`, `floor_conversion = 4`, `step_count = 10`.
  - `WALL -> FLOOR` if `floor_neighbors > floor_conversion`; `FLOOR -> WALL` if `(8 - floor_neighbors) > wall_conversion`.
- **Foliage clustering defaults**:
  - `chance_to_start_alive = 0.52`.
  - `ALIVE -> DEAD` if `alive_neighbors > 2` (overcrowding); `DEAD -> ALIVE` if `alive_neighbors == 2` (growth). Map surviving `ALIVE` cells to random plant/prop variants.

---

## Pattern 5 — GPU Shader World Map (Domain Warp + Whittaker Biomes + Rivers)

Offload biome classification, moisture halos, and edge outlines to a fragment shader fed by single-channel float (`R32F`) textures:

1. **2D→3D Domain Warp**: Evaluate `z = strength * noise2D(freq * x, freq * y)`, then sample `h = noise3D(x, y, z)`. Normalize `h` across `[min, max] -> [0, 1]` and pack into a 32-bit float texture (`R32F`).
2. **Discretized Color LUT + Offsets**: Quantize the biome/elevation gradient into hard bands (`color_lut`) and pass its stop offsets as a 1D `R32F` texture sampled via integer texel fetch.
3. **Rivers with Mipmap Moisture**: Pick river sources below `rivers_level.x`, connect to the nearest land peak above `rivers_level.y` plus 0–3 angled tributary branches (`20°–45°`, `0.3–0.65` length), rasterize into an `R32F` texture, and **generate mipmaps**.
4. **Fragment Shader Biomes**:
   - Latitude heat curve: `heat *= pow(sin(PI * uv.y), 2.0)`.
   - River moisture halo via coarse mip level: `river_blur = textureLod(rivers_map, uv + uv_perturb, 3.0).r`; boost `moisture = max(moisture, step(0.01, river_blur))`.
   - Carve riverbed elevation: `height = mix(height, river_elev, river_mask)`.
   - Classify `(heat, moisture)` above `land_level` into 10 Whittaker biomes (`ICE`, `TUNDRA`, `GRASSLAND`, `WOODLAND`, `BOREAL_FOREST`, `DESERT`, `SEASONAL_FOREST`, `TEMPERATE_RAINFOREST`, `SAVANNA`, `TROPICAL_RAINFOREST`).
5. **Sobel Contour Post-Process**: Run horizontal and vertical 3×3 Sobel kernels across the rendered world-map texture at `edge_width * texel_size` and blend `sqrt(dot(h, h) + dot(v, v))` toward `edge_color`.

---

## Pattern 6 — Infinite Sector Streaming, Stratified Blue Noise, Concentric Layers & Persistence

1. **Axis-Sliding Streaming**:
   - Deterministic sector seed: `seed = hash(master_seed, sector_x, sector_y, layer_tag)`.
   - When the player crosses a sector boundary (`offset = floor_int((player_pos - current_sector * sector_size) / sector_size)`), slide along each non-zero axis: generate only the newly entered leading row/column and evict/free the trailing row/column at `new_line - axis_count * sign(delta)`.
2. **Stratified Blue Noise (Zero-Rejection Spacing)**:
   - Pad the sector by `sector_margin`, subdivide into `W x W` subsectors (`W = ceil(sqrt(target_count))`), shuffle the subsector index list `[0 .. W*W - 1]`, pick the first `target_count` indices, and jitter one point inside each subsector's inner padded box.
3. **Concentric Layered Generation (Neighbor-Safe Order)**:
   - Order passes from outer to inner, shrinking the active sector radius by 1 ring per neighbor-dependent layer (`[current - half + layer_idx .. current + half - layer_idx]`):
     - Layer 0 (`seeds`): 3 random points per sector.
     - Layer 1 (`hubs / planets`): spawn at triangle centroid if `triangle_area(seeds) < threshold`.
     - Layer 2 (`satellites / moons`): seeded orbit rolls around each hub.
     - Layer 3 (`routes / trade lanes`): inspect all 8 neighbors for adjacent hubs and link them.
     - Layer 4 (`scatter / asteroid belts`): spawn only in sectors with a hub and **no** satellites or trade lanes (cleared by traffic).
   - Because outer layers extend further than inner layers, Layer 3 can read all 8 neighbors without uninitialized sector gaps.
4. **Delta Persistence**:
   - Store player/world edits in a sparse `modifications[sector_id]` map (e.g., `ADD_HUB(pos)`, `REMOVE_HUB`). Apply overrides inside Layer 1; dependent inner layers (`satellites`, `routes`, `scatter`) recompute deterministically around the edit.

---

## Pattern 7 — Composable Procedural Weapons & Modifiers

For roguelike weapon/skill generation (Binding-of-Isaac / Enter-the-Gungeon style stacking), split each weapon into 4 orthogonal parts:

1. **Hardpoint Layout**: List of local `(position, rotation)` muzzle transforms.
2. **Emitter**: Spawns projectiles or casts beams on fire cadence (`projectiles_per_second`, `lifetime`, `damage`).
3. **Motion Modifier Stack**: Ordered list of composable behaviors (`Straight`, `SineWave`, `Homing`) summed each frame (`vel += mod.update(dir, dt)`). **Clone/instantiate modifier state per projectile** so wave phase (`elapsed_time`) or target locks do not leak between active shots.
4. **Impact / Miss Event Hooks**: List of triggers (`Explosion`, `SplitEmitter`, `Chain`) filtered by `triggers_on_misses`. Pair projectile lifetimes with an **object pool** to avoid allocation spikes.

---

## Step-by-Step Debug Visualization & Pitfalls

- **Algorithm Visualization**: Gate step delays behind a toggle (`if step_time > 0: render_state(); await wait(step_time)`) and draw debug overlays (MST edges, sector grid, seed triangles). Disable/strip the delay for full-speed production builds.
- **Pitfalls**:
  - Never share mutable global RNG state across layers or sectors; instantiate or re-seed a local PRNG per `(sector_x, sector_y, layer_tag)`.
  - In layered infinite worlds, never let a neighbor-reading pass run at the same outer ring radius as the layer it depends on—shrink inner bounds by at least 1 sector per neighbor hop.
  - In physics-separated room generation, overcrowding `max_rooms` inside a tight spawn ellipse can prevent settling; enforce a maximum iteration/time cap and freeze rooms unconditionally at timeout.
  - For GPU world maps, ensure float textures use true 32-bit float packing (`R32F`) without 8-bit quantization, or height/offset lookups will band and tear.
