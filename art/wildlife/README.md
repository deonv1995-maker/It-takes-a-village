# Wildlife visual foundation — Alpha 11F.1

Original stylized-naturalist woodland creatures, sized in metres, with +Y up, +Z forward and feet at Y=0. The shared geometry builder uses anatomically shaped torso and limb cross-sections, a continuous watertight remeshed body on all eight variants, model-space coat markings and the existing shared surface atlas. Deer and lagomorph variants reuse their families; broader heads, feet, coat markings and tail silhouettes distinguish the creatures.

| Variant | Near LOD0 triangles | Distant LOD1 triangles |
|---|---:|---:|
| Red deer stag | 4,306 | 2,382 |
| Red deer doe | 4,328 | 2,262 |
| Brown hare | 3,400 | 1,614 |
| European rabbit | 3,550 | 1,666 |
| Red fox | 3,900 | 1,842 |
| Grey wolf | 3,902 | 1,842 |
| Wild boar | 4,378 | 2,566 |
| Badger | 3,502 | 1,592 |

Recipes define the species, variants, proposed habitat tags, size multiplier and meadow exhibits; geometry source holds profiles and landmarks. Generated manifest.json defines each asset's model paths, checksums, bounds, heights, and semantic limb/head/tail anchors. Anchors are authoring aids and not an actual rig, collider, hitbox, or animation skeleton. All animations, behavior, resource yields, hunting, spawning and simulation are deferred. The lower detail model preserves the same profile controls and shared coat information with a reduced remesh and detail triangle budget. It is not an animation-ready skinned mesh. Foot grounding, silhouette bounds, material and index contracts, deterministic regeneration, native Blender import, and the hosted static gallery are checked.

## Inspect
- /wildlife-gallery/: actual rendered model front-quarter and side profile, true-relative-scale lineup, and both GLB downloads per animal. Works without WebGL2.
- /wildlife/: isolated observation meadow, fourteen static posed wildlife placements, six location shortcuts, and shared touch navigation.
- Static scene assets opt into the existing instanced renderer's optional lods list. The meadow sets a 12m model-switch distance; other static scenes retain one detail level per asset. The authored poses deliberately have no physical collisions.

Run:
~~~sh
python tools/build_wildlife.py
blender -b -t 4 --python tools/render_wildlife.py
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
python tools/test_wildlife.py dist
node tools/test_forest_benchmark.cjs dist wildlife
~~~

The current visual review remains static. Real mobile frame timing and animation deformation quality are not measured. See [11F.1 visual foundation](../../docs/alpha-11f1-wildlife-visual-pass.md). Later passes need rigging, weights, gait and interaction clips, animation LOD and behavior built on shared entity and habitat systems rather than one-off species logic.
