# Animation Foundation 01 — Alpha 11D.1

First reusable rigging and animation study, using original approved art. Four representatives (resident, red deer doe, cow, hen) cover humanoid, quadruped and poultry families. Each uses both existing detail levels, with three in-place looping clips, giving eight independently usable skinned GLBs and twelve motion studies. Neither the original static geometry nor the previous walkable benchmarks are replaced.

## Contracts

- Recipes select a source pack/model, rig family and clip set. Rig topology is authored once per family using model-specific semantic anchors from the existing manifests; joint names and hierarchy match between LODs. Rest rotations are identity and inverse bind matrices preserve the source positions.
- Region-constrained segment weights are normalized over at most four bones per vertex. Original mesh attributes and textures are preserved. The approach is a reproducible starting point, not hand-refined final skinning. Loose clothing, fingers, fur/feathers and differing anatomical locomotion will need dedicated refinement.
- Animation clips are sampled into glTF rotation channels with loop-closed endpoints. Motion is in-place: no root-motion integration, foot IK, ground contact, tool attachment, hit detection, animation blending or behavior is implemented. The head-lowering and peck studies are gestures, not complete feeding interactions.
- An image-first gallery presents loops rendered by importing the actual skinned GLBs in Blender. Each clip is selectable, with a still by default and explicit playback, and both GLB downloads. That gallery intentionally avoids a second live renderer.
- The current benchmark renderer continues to consume the static art. Integrating GPU skinning, animation controller state, animation LOD, first-person hand rigging and NPC/player movement belongs to a subsequent validated technical pass.

## Reproduce

```sh
python tools/build_animation.py
python tools/test_animation.py
blender -b -t 4 -P tools/render_animation.py
python tools/pack_animation_previews.py
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
```

Native imports check mesh triangle counts, joint counts and animation tracks at both LODs. The GLB tests check rest-pose cancellation, normalized weights, joint index limits, source mesh attributes and checksums, clip timing and looping endpoints. Rendered samples permit artistic review (not a GPU or phone performance measurement). Wider character and animal coverage, species-specific gait, full-body IK and first-person rigging remain pending.

## Alpha 11D.2

The 10 model sets include three first-person rigs (axe, hammer, unlit torch), a woodcutter, horse, fox and the four original models. Each set has near and distant skinned GLBs. Equipment is parented to a shared grip joint using canonical equipment anchors. The mobile motion inspector draws 24 Blender-rendered frames per clip from a single WebP sheet and supports playback, speed and frame selection. The rig supports paw landmarks as well as hooves. Tail surfaces are isolated from leg weights. All clips remain in-place art studies. Runtime animation, foot IK, gameplay actions and independently animated fingers remain future work.
