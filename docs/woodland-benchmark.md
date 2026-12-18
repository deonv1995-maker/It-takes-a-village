# Woodland Testing Ground — Alpha 02

A deliberately limited, walkable mobile-browser benchmark for the V2 oak, birch and Scots pine GLB assets and Vegetation Pack 01. It is not the final world map or game renderer.

## Features
- Fixed deterministic tree distribution, three adjustable densities (80, 160, 240 trees), varied tree scale and rotation.
- Touch movement joystick, drag-to-look, desktop keyboard movement, reset position and simple trunk-cylinder collision.
- Procedural terrain and winding trail for scale and navigation testing. Materials are placeholders pending the vegetation and terrain packs.
- Shared model textures by species; per-species and per-LOD instanced draw groups; 19 m near-detail threshold, 73 m render-distance threshold and coarse view-direction culling. These values are experimental, not locked game budgets.
- Frame-rate readout, submitted trees, estimated submitted triangle count including terrain, and draw calls.
- Hosted as a separate route in the existing private asset studio. The previous Tree Studio and rendered-view fallback remain available.

## Rebuild
```
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
node tools/test_forest_benchmark.cjs dist
```

The first command copies the actual canonical GLBs and rendered previews; the second builds the benchmark and adds its link to the Tree Studio. The last command runs a mocked WebGL/browser environment to verify loading of all six GLBs, first frame submission, controls and deterministic generation of 240 candidate trees. This is a control-flow test, not a real GPU test. JavaScript syntax checks and private site publication succeeded; actual Android browser rendering and performance still require device review.

## Next
Test performance at all three densities and check visibility, silhouette, LOD transitions, navigation and resource use on representative mobile hardware before adding more tree or vegetation families. Use measured results to refine triangle counts, transparency overdraw, and distance/quality settings. No gameplay architecture is committed by this benchmark.

## Alpha 02 addition — forest-floor assets
- Nine actual GLB vegetation/debris assets and rendered gallery. See [Vegetation Pack 01](../art/vegetation/README.md).
- Separate ground cover setting: off, 700, 1,800 (default), 3,600. Seeded placements use approximate shade, path proximity, elevation and slope; avoid trail core and trunks. Includes varied asset scale and rotation, species-specific distance cutoffs and subtle plant sway.
- Rebuild vegetation before updating the hosted benchmark: `python tools/build_vegetation.py`; render previews with Blender as described in the pack README; then run the existing hosted studio and benchmark build steps.
- The updated mocked test loads all 15 GLBs, verifies the cover toggle and complete deterministic candidate set, and exercises input and draw submission. It is not a GPU benchmark. Actual mobile frame rates, alpha overdraw and visual review remain open.
- Next: review the forest cover balance on device and produce the rocks and terrain materials pack.
