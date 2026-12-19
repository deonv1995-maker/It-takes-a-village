# Livestock Pack 01 — Alpha 11B

Eleven original domestic animal variants across seven species. All models use the same metre-based, +Y-up, +Z-forward anatomical loft pipeline and shared opaque fur/marking texture established in Alpha 11A. Each variant has its own coat and silhouette, grounded feet, model-space landmarks, and two detail levels. Poultry use wing/leg anchors; quadrupeds use front/hind limb anchors. These are authoring aids, not a rig.

| Variant | LOD0 triangles | LOD1 triangles |
|---|---:|---:|
| Brown hen | 3,128 | 1,832 |
| Rooster | 3,556 | 2,054 |
| Farm sow | 2,956 | 1,636 |
| Farm boar | 2,956 | 1,636 |
| Dairy cow | 3,704 | 2,002 |
| Bull | 3,336 | 1,804 |
| Wool sheep | 3,012 | 1,604 |
| Ram | 3,484 | 1,896 |
| Farm goat | 2,816 | 1,520 |
| Bay horse | 3,464 | 1,812 |
| Grey donkey | 3,212 | 1,670 |

## Source of truth

The recipe file owns catalogue labels, species, adult sex variants, size multipliers, proposed housing links, and observation placements. The geometry profiles define body proportions and actual landmark positions. The shared animal export module generates the per-pack manifest from the source geometry and verifies model budgets, finite normals, indices, bounds and LOD ratios. The wildlife pack's existing shared fur texture is reused. Refactoring the pipeline was verified against the preceding release: all 16 wildlife GLBs, shared texture, and wildlife manifest regenerate byte-for-byte unchanged.

The housing associations are art-review links to existing building assets, not job assignments or livestock capacity rules. Chicken coop, pigsty, cowshed, sheepfold and stable are reused without changing their source art. The six farm plots place 19 static animals alongside six building instances. The scene uses the existing optional LOD mechanism at 12m, with 11 model types, 5 unique existing structures, and 52 startup downloads. There is no new renderer or physics subsystem.

## Rebuild and inspect

- /livestock-gallery/ contains 23 actual rendered model images and both detail-model downloads per variant.
- /livestock/ is the walkable observation farm with six inspection shortcuts and ordinary touch navigation.
- Native Blender imports verify each detailed and lower-detail GLB. Contract checks validate GLB metadata, hashes, grounded bounds, all gallery assets and links, and housing references. The mocked renderer checks near/distant submission for every distinct livestock variant and entry access to each reused building.

~~~sh
python tools/build_livestock.py
blender -b -t 4 --python tools/render_livestock.py
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
python tools/test_livestock.py dist
node tools/test_forest_benchmark.cjs dist livestock
~~~

Separate visual assets only: no rig, animations, babies, live animal collision, breeding, feeding, milk/egg/wool production, mounts, NPC jobs, animal AI or actual mobile FPS measurement. Future systems should consume shared species, life-stage, item, job, shelter and animal state definitions rather than infer gameplay from mesh names. The exact yields, capacities, growth and breeding rules remain to be designed.
