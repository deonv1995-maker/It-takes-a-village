# Alpha 11E.6d — offhand torch motion candidate

The existing approved `woman-torch` carry rig is immutable input. The shared action exporter now accepts named motion profiles with loop/end-pose metadata and optional gameplay impact markers. It retains the prior axe, hammer and shovel behavior. The torch clips intentionally have no impact or harvesting markers:
- `torch_idle` (2.4 seconds, loop, ready → ready)
- `torch_walk` (1.0 second, loop, ready → ready)
- `torch_equip` (0.4 seconds, one shot, stowed → ready)
- `torch_stow` (0.4 seconds, one shot, ready → stowed)

Build: `python tools/build_pilot_torch_action.py`. Validate: `python tools/test_pilot_tool_action.py art/character-pilot-actions/torch/manifest.json`. Render: build axe and hammer then `blender -b -t 4 -P tools/render_pilot_torch_action.py`. The original GLB geometry and contact geometry are unchanged; all five digit clearances pass. Ready and stowed endpoints are shared exactly across clips.

The independent camera mount and animation root permit a separate left-hand channel from a right-hand axe or hammer. Blender reviewed 754 independently sampled phase pairs per right tool (13 torch phases for each of idle and walk × 29 action phases); no cross-hand render-mesh intersections were found. The paired review uses the existing female torch and male axe/hammer art, so this is a mixed-pilot positioning test, not a final same-character equipment set. The original torch is unlit.

Runtime contract for later integration: torch reserves the left hand; a one-handed tool may reserve the right. Two-handed shovel use must stow the torch first. Equipment state, torch ignition/light, durability, inventory and resource mechanics remain gameplay-owned, not animation-owned. Equip/stow orchestration and runtime blending remain pending. No playable-game change or new flame rendering is included. Full articulated arms, character-matched offhand models, continuous engine/mobile testing and integration are outstanding.
