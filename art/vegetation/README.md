# Vegetation Pack 01 — Forest Floor

Original preproduction asset pack for our approved painterly stylised realism direction. Nine engine-neutral GLB models in metre scale, Y-up coordinates.

![Rendered vegetation model collection](previews/asset-lineup.jpg)

| Asset | Triangles | Geometry |
| --- | ---: | --- |
| Woodland fern | 16 | Layered curved alpha-cutout cards |
| Grass tuft | 12 | Crossed curved alpha-cutout cards |
| Wildflowers | 8 | Fine curved alpha-cutout cards |
| Berry bush | 20 | Crossed curved alpha-cutout cards |
| Moss and leaf litter | 2 | Ground-level cutout |
| Mushroom cluster | 444 | Volumetric caps and stems, material samples from original artwork |
| Birch sapling | 246 | Branch geometry and cutout foliage |
| Fallen log | 120 | Bark geometry and end-grain faces |
| Branch litter | 135 | Tapered three-dimensional twigs |

## Source and rebuild
- Original texture atlas in `source/`, technical crops and reusable materials in `textures/`, portable self-contained GLBs in `models/`, and actual rendered assets in `previews/`.
- Run `python tools/build_vegetation.py` from repo root (numpy/Pillow).
- Run `blender -b -t 4 --python tools/render_vegetation.py` to validate and render all nine assets.
- Shared geometry and GLB exporter are in `tools/asset_geometry.py` and `tools/gltf_asset.py`, used by both tree and vegetation authoring. A tree rebuild produced byte-identical V2 GLBs and manifest, preserving the existing pack.

## Woodland Alpha 02
The benchmark uses seeded habitat-weighted clustered placements and scale/rotation variation, with plant selection influenced by proximity to active trees, trail edges and the terrain's elevation/slope. These are visual shade and dampness heuristics, not simulated growing conditions. Foliage cards are deliberately simplified for browser performance. Small assets are culled at species-specific experimental ranges; shared named textures and instanced draw groups reduce redundant GPU resources. Vegetation can be switched off or set to 700, 1,800 or 3,600 candidate placements. A small shader sway affects upright cutout foliage only. Actual asset rendering fidelity and alpha-overdraw cost still require phone testing.

Verification: all nine GLBs imported with the manifest's expected triangle counts, nine actual model renders inspected, the 15-model mocked loading and control-flow checks passed, and the private updated Site published successfully. No real GPU FPS measurement was performed in this environment.

## Original artwork prompt

Use case: stylized-concept. Asset type: production texture cutout atlas for original painterly stylised realism mobile 3D game It Takes a Village. Exactly six separate isolated botanical foliage and ground-detail sprites laid out as a clean 3-column by 2-row grid, equal-size cells with large transparent padding, no border, no text. TOP ROW left: a single fan of several elegant green woodland fern fronds with visible feathery pinnate leaflets; middle: a dense irregular tuft of upright fine forest grasses, rich sage green with a few dry ochre tips; right: a small delicate spray of woodland wildflowers, a few tiny white cream daisies and muted lavender flowers on thin green stems and leaves. BOTTOM ROW left: a rounded airy leafy bramble/bilberry bush sprig with realistic small green leaves, a few subtle dark berries, brown stems; middle: a low cluster of several pale ochre and reddish-brown woodland mushrooms on short stems, front-facing side view; right: a flat irregular overhead patch of vivid green forest moss, scattered tiny leaves and bark litter, transparent around the moss patch. Natural believable botanical forms, distinct silhouettes, painterly hand-painted textures compatible with the warm atmospheric forest color palette of the game, softly varied diffuse lighting, no cast shadows or ground under the isolated cutouts. No overlapping cells, no labels, logos or watermarks. TRUE TRANSPARENT background in all empty spaces. Preserve fine leaf and grass edges, use original designs only. The cutouts will be used as alpha-masked 3D foliage texture cards. Wide landscape composition.
