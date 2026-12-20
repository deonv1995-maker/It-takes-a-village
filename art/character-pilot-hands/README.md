# Alpha 11E.4 — first-person hand pilot

Four anatomical first-person arm/hand assets (male/female, left/right) extracted from the same approved pilot body source, cloth shells, per-vertex cloth colors and exact embedded skin atlas. The forearm crop is camera-facing, while a connected sleeve selection discards unrelated torso islands. The intentionally open upper-arm root is outside the intended camera framing. Metres and the existing canonical grip frame (+X handle axis, +Y palm normal) are retained. Each arm is below 5,000 triangles and uses an independent 18-joint viewmodel rig: forearm, wrist, grip socket and three joints for each digit. The world-character and stable equipment packs are unchanged. Canonical stone axe and unlit torch examples attach to the grip socket without modifying equipment geometry. The open/close and carry clips are review poses, not a complete collision-solved grip or gameplay action system.

Build from repository root:

- `python tools/build_pilot_hands.py`
- `python tools/test_pilot_hands.py`
- `blender -b -t 4 --python-exit-code 1 -P tools/render_pilot_hands.py`
- `python tools/pack_pilot_hand_previews.py`
- `python tools/build_pilot_hand_gallery.py dist`

The inspector uses native rendered motion playback and palm-side close-ups of the actual rigged models. Review precise handle contact, thumb opposition, fingernail/knuckle detail, sleeve deformation and root-camera clipping before promotion. Further tool actions, off-hand combinations, two-hand IK, runtime equipment selection and physical-device performance remain separate gates. No gameplay controller changes.
