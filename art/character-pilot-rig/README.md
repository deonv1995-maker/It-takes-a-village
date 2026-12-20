# Alpha 11E.3 — shared humanoid motion pilot

Derived, independent review GLBs for the approved 11E.2a man and woman at both LODs. The existing 17-joint humanoid hierarchy, animation semantics, idle and in-place walk clips are reused, with anatomical pilot-specific skin binding based on semantic anchors and atlas regions. The original static geometry, materials, textures, triangle counts and stable NPC/animation catalogue are unchanged. Head/hair and fingertips remain rigid; fingers are not individually articulated. The dress is skinned, not physically simulated.

Build from the repository root:

- `python tools/build_pilot_rig.py`
- `python tools/test_pilot_rig.py`
- `blender -b -t 4 --python-exit-code 1 -P tools/render_pilot_rig.py`
- `python tools/pack_pilot_rig_previews.py`
- `python tools/build_pilot_rig_gallery.py dist`

Frame intermediates are excluded from version control. Each gallery clip is a native Blender render of the selected actual GLB, not an interactive 3D viewer. Each GLB contains the two animation clips and is downloadable. This is a review gate, not game integration. Foot planting, garment clearance (especially the apron and tunic during motion), finger articulation, first-person arms/grips, larger actions and device performance must be validated before runtime promotion. No gameplay/controller architecture changes.
