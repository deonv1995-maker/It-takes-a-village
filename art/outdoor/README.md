# Outdoor Village Pack 01 — Alpha 10B

Fifteen original, floor-origin, metre-scale props use the existing architecture materials and shared GLB exporter. 6,471 triangles in total across unique models; the largest individual model, the two-wheel cart, has 1,180 triangles. Models embed their required textures for portable use. No new rendering system or texture family is required.

| Family | Assets |
| --- | --- |
| Storage and trade | Closed barrel, open barrel, slatted crate, wicker basket, tied grain sack |
| Yard and farm | Bound straw bale, stacked firewood, chopping block, watering trough |
| Transport | Wheelbarrow, two-wheel merchant cart |
| Street details | Laundry line, directional sign, post lantern, outdoor bench |

The authored `recipes.json` defines the asset descriptions, optional collision overrides and 29-instance test scene (three existing buildings and 26 independent prop placements). `manifest.json` is generated from the actual mesh extents, collision metadata and model hashes. Ground contact is normalized to Y=0; asymmetric silhouettes use conservative symmetric footprint exclusion bounds. Footprint collision is limited to solid pieces; the laundry line has separate post and cloth collision boxes with an open gap, lantern and sign use post-only collision, and the small carry basket is decorative. Geometry and collision stay separate from future resource, storage, equipment, placement or NPC systems.

## Build and review

- `python tools/build_outdoor.py` rebuilds the 15 GLBs and manifest deterministically.
- `blender -b -t 4 --python tools/render_outdoor.py` verifies actual GLB imports, renders every model and renders one overall village studio view plus three yard closeups. `-- --scenes-only` optionally regenerates scene views.
- Use the shared hosted build in `docs/woodland-benchmark.md`. The walkable route is `/outdoors/` and the image-based gallery is `/outdoor-gallery/`; individual GLB downloads are available even without WebGL2.
- `node tools/test_forest_benchmark.cjs dist outdoors` checks all asset types, grounding, solid objects, door approaches, laundry gap, lantern clearance, lane passage, cover exclusion and all landmark shortcuts.

The three yards are illustrative, not final world layout. Cart wheels, laundry, lantern and trough water are static visuals, not animated or interactive. The directional boards are intentionally unlettered until real destinations are designed. No inventory, resource transfer, lighting simulation or mobile GPU performance test yet.
