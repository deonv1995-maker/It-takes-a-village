# Standalone Interior Pack 01 — Alpha 10A

Fourteen original metre-scale, floor-origin models, with 6,256 triangles in total (each below 1,000). All use the established architecture textures and the shared GLB exporter; each GLB embeds its required textures and is independently reusable. `interior_recipes.json` is the authored dimensions, collision, surface-anchor and scene placement source. `manifest.json` is generated from it, with per-model triangle counts, bytes and hashes.

| Family | Assets |
| --- | --- |
| Sleeping | Single and double bed |
| Dining | Table, chair, bench |
| Storage | Chest, cupboard, open shelf |
| Cooking | Pot, tripod, stone firepit |
| Lighting and textiles | Iron lantern, tallow candle, woven rug |

The furnished-home art test uses the existing cottage and family house plus 19 independent prop placements. House-local placements use the parent's floor height; attached objects use named parent surface heights. Transforms are flattened into the generated manifest for the shared renderer. Solid floor-standing furniture uses collision footprints; small tabletop decorations and the rug are nonblocking. The existing houses and their architectural fixtures remain unchanged. Cutaway renders are inspection-only, not alternate house geometry.

## Build and verify

- `python tools/build_props.py` produces models and the manifest.
- `blender -b -t 4 --python tools/render_props.py` renders individual assets and the two furnished cutaways.
- Use the existing hosted build steps in `docs/woodland-benchmark.md` for `/interiors/` and `/interior-gallery/`.
- Run `node tools/test_forest_benchmark.cjs dist interiors` to check doors, aisle clearance, collision, walkable rug and floor, supported accessories, ground-cover exclusion and landmark destinations.

The scene is not a final floor plan or gameplay system. Props are currently static: no placement interface, inventory, storage, crafting, sleeping, doors, or dynamic light/fire simulation. Furniture geometry budgets are art targets, not measured mobile FPS. Outdoor village decorations, equipment, construction states and real-device performance validation remain open.
