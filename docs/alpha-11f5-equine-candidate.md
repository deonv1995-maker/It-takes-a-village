# Alpha 11F.5 — independent horse candidate

The previous procedural horses remain untouched. The new candidate is an **independent third-party CC0 model**, not a game extraction, not a custom sculpt, and not yet the selected production horse. Source: [Mint Bay Horse](https://mint.gg/free-3d-models/bay-horse), CC0 1.0; retained source file and checksum in `art/equine-master/manifest.json`. The original has 19,526 triangles, packed base color, ORM and normal textures, no skeletal rig or animation.

The new static review pipeline imports the source into Blender, normalizes it to 2.08 m overall height with the hoof plane at ground, generates independent 12,000 and 4,000 triangle decimation LODs, and packs the diffuse texture and normals into the established single-primitive GLB schema. Existing renderer only supports diffuse texture, so normal and ORM maps are not shown in this test. Decimation is not animation retopology. No new game systems, NPC behavior, or existing animal assets changed.

Approval gate: compare actual rendered mesh against 11F.4 and current woodcutter at identical unit scale, inspect side profile and clay silhouette, assess mane/face/coat. If approved, prepare animation-oriented topology and skeleton with hoof contact and joint limits, then test locomotion and mobile performance. Do not assume this is final quality: eye/face definition and mane texture still merit review.

Checks: Blender native import of both runtime LODs, real model renders, mocked forest renderer startup and LOD submission. Device FPS not measured.
