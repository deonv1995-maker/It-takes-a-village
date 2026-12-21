# Alpha 11E.13 — village activity review

This is a behavior demonstration, not an economy or full AI system. The
existing renderer, actor identity, gestures, skins, and steering are reused.

- Data-driven roles and station positions in `art/npc-behavior/recipes.json`.
  Six station types support timber, metal inspection, catch, crops, herbs
  and linen preparation. Authentic existing workbench/anvil/resource GLBs
  are placed using the shared village collider system. Their standing goals
  are derived from the station orientation.
- A separate behavior controller owns exclusive reservations and state
  transitions (waiting, traveling, working, resting). It submits goals to
  the existing forward-only locomotion. Blocked or timed-out travel releases
  the reservation; there is no second movement implementation.
- Workers perform bounded upper-body inspection/sorting gestures, release
  their station, visit a break spot and later repeat. Elders and children
  are assigned rest/social activities rather than work. Paired resting NPCs
  exchange nonverbal nods and gestures; no dialogue or voice is simulated.
- Daily activities is the default yard mode. The counts show current work,
  travel, waiting, rest, paired chat and completed demonstration activities.
  Previous Wander, Turn drill, Walk in place, Idle, Pause and LOD controls
  remain. The work area has six work slots and six break spots, so the
  44-person crowd intentionally includes waiting NPCs; local steering can
  congest and is not a replacement for full navigation/pathfinding.

Verification: 11- and 44-actor deterministic routine simulation, exclusive
occupancy, safe goal placement, valid roles, completed work/rest, paired
conversation, original turn/motion/skin tests, native shader compile,
and actual built scene collision/steering simulation. The default scene
completed 27 work demonstrations across all six stations in 110 seconds
of simulated time. These are test results, not real economic production
or phone performance. Station resource props are static; no held tools or
resource transfer is implemented yet.
