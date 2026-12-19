# Equipment and Resource Pack 01 — Alpha 10C

Thirty original independently reusable metre-scale GLB models, 8,465 triangles across all unique assets, maximum 848 per asset. Existing wood, stone, iron, thatch, leather and cloth materials are reused; a tiny deterministic neutral organic texture is introduced for food and harvested foliage to avoid a woven-cloth look. Every GLB embeds its required textures.

| Family | Assets |
| --- | --- |
| Woodworking and mining | Stone axe, iron axe, hammer, pickaxe |
| Farming and earthwork | Shovel, hoe, sickle, scythe |
| Fishing | Rod, net, harvested river fish |
| Workshop hand tools | Hand saw, utility knife, unlit torch |
| Workshop stations | Workbench, stump-mounted anvil, grindstone, spinning wheel |
| Gathered materials | Stick, loose stone, iron ore, clay, cut log, wood plank |
| Harvested crops | Wheat sheaf, flax bundle, grass bundle, berries |
| Animal products | Prepared hide, meat portion |

## Data contract

The art-only `recipes.json` describes asset labels, categories, two existing workshop buildings, separate stations, seven bench displays and landmark locations. `manifest.json` is generated; it provides real bounds, per-asset triangle count, size, SHA-256, and semantic metadata. All models have Y-up floor origins, resting on the XZ plane. Twelve handheld tools have a model-local `grip.position`, `grip.handleAxis` (+X), `grip.palmNormal` (+Y), and `grip.workingPoint`. These are initial art anchors for a future held-item transformation, not final animations, tool reach, collision or combat definitions. The scythe additionally depicts side grips; its primary anchor is on the rear side grip. Supporting tool mechanics and grip adaptation belong to future player/NPC equipment systems.

The workbench exposes a named top surface and a usable area derived from its authored geometry. Deterministic row packing centers the independent resting assets in the area without bounding rectangle overlaps. All 26 small objects are nonblocking; the four station types use solid collision footprints. The separate 38-instance equipment yard is illustrative rather than a final crafting location. Existing architecture and renderer are reused unchanged.

## Build and verify

- `python tools/build_equipment.py` generates the neutral organic texture, 30 GLBs and manifest.
- `blender -b -t 4 --python tools/render_equipment.py` verifies imports, renders all 30 assets and seven actual exhibit views. Optional `-- --only=pickaxe,berries` restricts individual rerenders while rebuilding the exhibit images.
- Build the hosted previews as described in `docs/woodland-benchmark.md`; routes are `/equipment/` and `/equipment-gallery/`. Gallery renders and native GLB downloads work without WebGL2.
- `node tools/test_forest_benchmark.cjs dist equipment` runs startup, all asset/placement counts, grip bounds, surface placement, nonoverlap, parent transforms, station collision, workshop entrances, lane clearance, land cover and shortcut tests.

No actual equip/harvest/crafting mechanics, inventory quantities, durability, animations, working lights or resource density decisions are implemented. No measured phone frame rate yet. The harvested resource models are distinct from existing terrain scatter and crop vegetation models; gameplay integration must assign items and quantities through one future item catalogue, not derive identity from visual asset paths.
