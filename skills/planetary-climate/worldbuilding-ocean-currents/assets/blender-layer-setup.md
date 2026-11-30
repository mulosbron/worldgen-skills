# Blender 6-Layer Transparent Climate Mapping Setup

For analog 3D globe painting (as demonstrated in Artifexian's Worldbuilder's Log), set up 6 transparent image texture layers stacked over your base planet map in the Shader Editor.

## 1. Create Image Texture Layers

In Shader Editor (`Shift + A` -> `Image Texture` -> `New`), create 6 textures matching your base map resolution (e.g., `5000 x 2500`), setting Color Alpha to `0` and checking `Alpha`:

1. `Summer Sea Ice`
2. `Winter Sea Ice`
3. `Summer Ocean Currents`
4. `Winter Ocean Currents`
5. `Summer Wind Patterns`
6. `Winter Wind Patterns`

## 2. Chain with Mix Color Nodes

For each layer in order:

1. Add `Shift + A` -> `Mix` -> switch data type from `Float` to `Color`.
2. Connect the previous layer (or Base Map for the first node) yellow `Color` output into socket `A`.
3. Connect the new layer yellow `Color` output into socket `B`.
4. Connect the new layer gray `Alpha` output into `Factor`.
5. Collapse the Mix node and place it beside its layer.
6. Feed the final Mix node `Color` output into the `Emission` shader color input.

## 3. Fast Workflow Controls

- **Toggle Layer Visibility:** Select the Mix node beside any layer and press `M` to mute (hide) or unmute (show).
- **Split Workspace:** In `Texture Paint`, drag up a bottom pane and switch it to `Shader Editor` so you can toggle layers without leaving paint mode.
- **2D-to-3D Handoff:** Sketch complex wind spirals in 2D first, export as a bright yellow transparent PNG onto a temporary `Winds Template` layer, then trace and refine poles and seam edges on the 3D globe.
