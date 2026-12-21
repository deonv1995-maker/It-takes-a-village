# Alpha 11E.10 — relaxed NPC motion

User review of 11E.9 noted wide feet, arms held away from the body,
rigid gait and tense hands. This candidate retains the approved NPC shape,
hair-palette system, face corrections and the 17-joint skinning contract.

- Derive each of the 11 NPCs at both LODs directly from the approved
  individuality and age GLBs. Their original files are not overwritten in
  the game-art repository.
- Replace the sagittal-only motion with 3D two-bone knee/ankle targets.
  The stance width is now about 59–69% of the original across the pack,
  with mild lateral weight transfer, narrower footfall, small toe rotation,
  and continuous planted-foot targets.
- Arms adduct toward the body, elbows flex with delayed swing; wrists
  articulate and exposed fingertips receive a bounded rest-shape curl.
  No extra skeletal bones or vertex count. The hands are not individually
  articulated fingers, and the garments still use existing skinning.
- Motion uses the same stride/duration source and the existing wander
  controller, now with deterministic pace variation and gradual braking.
- Both LODs retain the same pose and vertex weights; texture, topology,
  and atlas identity are unchanged.
- Studio model URLs are reused, preserving all earlier review routes.
  The updated posed walk thumbnails reflect the new candidate; original
  design/rest previews remain references to the previous art study.

Build approved prerequisite packs, then:
```sh
python tools/build_npc_relaxed.py
python tools/test_npc_relaxed.py
blender -b -t 4 --python-exit-code 1 -P tools/render_npc_relaxed.py
python tools/build_npc_motion_benchmark.py dist
node tools/test_npc_motion.cjs dist
```
Python tests sample the actual exported joint tracks and all vertices
for floor clearance, stance width, data integrity, loop continuity and
bounded hand geometry changes at both LODs. Blender imports and renders
each candidate. Existing browser-mock and native GLES shader checks verify
the yard flow. Actual device movement fluidity and FPS still need review.
