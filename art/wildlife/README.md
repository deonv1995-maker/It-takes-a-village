# Wildlife Pack 01 — Alpha 11A

Original stylized-naturalist woodland creatures, sized in metres, with +Y up, +Z forward and feet at Y=0. The shared geometry builder uses artist-authored anatomically shaped torso and limb cross-sections, smooth area-weighted normals, model-space coat markings and one opaque material with a shared seamless fur texture. Deer and lagomorph variants reuse their families; broader heads, feet, coat markings and tail silhouettes distinguish the creatures.

| Variant | Near LOD0 triangles | Distant LOD1 triangles |
|---|---:|---:|
| Red deer stag | 3,628 | 2,004 |
| Red deer doe | 3,180 | 1,736 |
| Brown hare | 2,836 | 1,456 |
| European rabbit | 2,836 | 1,456 |
| Red fox | 3,948 | 2,328 |
| Grey wolf | 3,948 | 2,328 |
| Wild boar | 3,232 | 1,806 |
| Badger | 3,324 | 2,018 |

Recipes define the species, variants, proposed habitat tags, size multiplier and meadow exhibits; geometry source holds profiles and landmarks. Generated manifest.json defines each asset's model paths, checksums, bounds, heights, and semantic limb/head/tail anchors. Anchors are authoring aids and not an actual rig, collider, hitbox, or animation skeleton. All animations, behavior, resource yields, hunting, spawning and simulation are deferred. The lower detail model preserves the same profile controls and reduces radial subdivisions, sharing the same coat information. It is not an animation-ready skinned mesh. Foot grounding, silhouette bounds, material and index contracts, deterministic regeneration, native Blender import, and the hosted static gallery are checked.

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

Real mobile frame timing and animation deformation quality are not measured. Later passes need rigging, weights, gait and interaction clips, animation LOD and behavior built on shared entity and habitat systems rather than one-off species logic.
