# Woodland Testing Ground — Alpha 01

A deliberately limited, walkable mobile-browser benchmark for the V2 oak, birch and Scots pine GLB assets. It is not the final world map or game renderer.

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
