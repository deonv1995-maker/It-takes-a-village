# Alpha 11E.3 — shared humanoid motion pilot

Derived, independent review GLBs for the approved 11E.2a man and woman at both LODs. The existing 17-joint humanoid hierarchy, animation semantics, idle and in-place walk clips are reused, with anatomical pilot-specific skin binding based on semantic anchors and atlas regions. The original static geometry, materials, textures, triangle counts and stable NPC/animation catalogue are unchanged. Head/hair and fingertips remain rigid; fingers are not individually articulated. The dress is skinned, not physically simulated.

Build from the repository root:

- `python tools/build_pilot_rig.py`
- `python tools/test_pilot_rig.py`
- `blender -b -t 4 --python-exit-code 1 -P tools/render_pilot_rig.py`
- `python tools/pack_pilot_rig_previews.py`
- `python tools/build_pilot_rig_gallery.py dist`

Frame intermediates are excluded from version control. Each gallery clip is a native Blender render of the selected actual GLB, not an interactive 3D viewer. Each GLB contains the two animation clips and is downloadable. This is a review gate, not game integration. Foot planting, garment clearance (especially the apron and tunic during motion), finger articulation, first-person arms/grips, larger actions and device performance must be validated before runtime promotion. No gameplay/controller architecture changes.

## Alpha 11E.3a — gait and garment clearance

The pilot retains the same 17-joint hierarchy and byte-identical approved static sources. A sagittal two-link ankle-target solve replaces the swing-only walk; the pelvis moves slightly downward for reach, feet counter-rotate to remain level, and the skirt uses a shorter stride. The exported in-place walk was checked for each ankle target and support-sole contact at all animation keyframes (`python tools/test_pilot_gait.py`, 1 mm tolerance). This is not a runtime IK solver or proof of foot planting while moving in a terrain/navigation controller.

Tunic and skirt weights exclude the lower-arm influence from central cloth; the fitted apron samples its underlying dress triangle weights. A single animation-only, waist- and edge-tapered up to 18 mm apron clearance target is active during walking (idle and neutral remain zero); no physics or extra joints. Both LODs retain their original triangle counts. The viewer now includes side-angle walking playback of the actual skinned GLBs. Garment folds and occasional intersections at more extreme poses remain possible; verify close-ups, clip blending, tool grip, individually articulated fingers, physical-device performance and runtime locomotion before promotion.
