---
name: krita-physical-atlas-workflow
description: Complete Krita multi-layer workflow, hypsometric elevation color palette, bathymetry layering, brush selection, and hillshading technique for creating realistic physical relief atlas maps. Use when painting a physical atlas map in Krita or GIMP, setting up layers, or choosing hypsometric elevation colors.
allowed-tools: map_design_tools
---

# Krita Physical Atlas Workflow

A structured, non-destructive Krita workflow for transforming a rough continent sketch into a school-atlas-style physical relief map with bathymetry, hypsometric altitude colors, rivers, and textured hillshading.

## When to Use

- Converting a rough map sketch into a realistic physical relief atlas
- Setting up a clean Krita/GIMP layer hierarchy (never paint on one layer)
- Selecting hypsometric elevation and ocean depth color palettes
- Adding organic rock texture, snowcaps, and directional mountain shadows

## Strict Layer Stack (Bottom to Top)

1. `01_Canvas_Paper` - Blank paper or parchment base.
2. `02_Ocean_Deep_Base` - Deep ocean blue painted with subtle brush texture (avoid flat MS-Paint bucket fills).
3. `03_Ocean_Trenches` - Darker deep-sea trenches placed along tectonic subduction zones.
4. `04_Bathymetry_Mid` - Intermediate ocean blue for mid-depth basins.
5. `05_Continental_Shelf` - Light cyan or near-white halo hugging every continent and island coast to make landmasses pop.
6. `06_Land_Lowland_Base` - Flat meadow/prairie green representing sea-level plains and valleys (canvas zero for land).
7. `07_Plateaus_And_Dry_Zones` - Yellow and ochre washes beneath mountains for plateaus and arid transitions.
8. `08_Mountains_Transition_Orange` - Intermediate orange blending ochre plateaus into high ranges.
9. `09_Mountains_Main_Ranges` - Brick red or classic dark brown following tectonic ridgelines, plus lighter clay tones on lower slopes where rivers descend.
10. `10_Snow_And_Glaciers` - Soft gray base topped with crisp pure white on the highest peaks, plus polar tundra/glacier caps.
11. `11_Vegetation_Basin_Shadows` - Darker, saturated green along humid river basins and dense forests.
12. `12_Coastline_Outline` - Clean, faithful, irregular coastline trace (black or dark sepia; never overly geometric or rounded).
13. `13_Rivers_And_DropShadow` - Bright cyan-blue rivers starting in snowy peaks and flowing to sea (never coast-to-coast), with a subtle low-opacity shadow layer underneath.
14. `14_Relief_Hillshading_Contours` - Rough dark blue-black shadows on one side of mountain ridges and soft shadows in lowland depressions.
15. `15_Labels_And_Typography` - Atlas names, seas, ranges, and scale bar.

## Brush and Texture Rules

- **NO Airbrush**: Airbrushes make terrain look plastic and blurry.
- **Use Textured Brushes**: Choose chalk, charcoal, dry bristle, or grainy pencil brushes that leave organic earth roughness.
- **Rivers**: Use a fine ink pen with pressure dynamics so tributaries start thin and widen downstream.
- **Ocean Depth Finish**: Apply a large, low-opacity deep blue brush to soften contrast and add natural oceanic depth variation.

## Automation Helper

Run `scripts/krita_atlas_palette_generator.py` to export a ready-to-import `krita_physical_atlas.gpl` swatch palette and visual reference card.

## Gotchas

- Never flatten land, sea, and rivers onto a single layer; you will lose the ability to adjust ocean contrast or river shadows cleanly.
- Physical relief maps and biome maps naturally overlap (e.g., darker greens in humid river valleys, yellow-ochre in dry plateaus); embrace subtle climatic hints while keeping elevation readability primary.
