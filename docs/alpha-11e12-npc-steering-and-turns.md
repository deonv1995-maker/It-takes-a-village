# Alpha 11E.12 — starts, stops and turning

Follow-up to 11E.11: improve the continuity of steering without modifying the
approved models, rig, organic gesture layer or shared collision definitions.

- Avoidance chooses an obstacle-clear heading with a midpoint/far look-ahead
  and a short stable detour commitment. Translation always follows the visible
  body-forward vector instead of applying lateral fallback steps.
- Angular acceleration and maximum yaw velocity are bounded. Speed approaches
  the desired pace based on heading alignment, stopping distance and
  collision clearance. Temporary obstructions cause a stopped/replanned
  actor rather than a sideways-skating one.
- Actual translation remains the main gait-clock source. A stationary turn
  advances it by angular displacement and blends a shallow stepping pose
  into idle. Upper-body turn intent adds a restrained anticipatory look
  and lean. This is **not exact turn-in-place foot locking**; a dedicated
  turn-foot solver remains possible if visual review warrants it.
- Add a **Turn drill** yard mode: consecutive alternating quarter- and
  half-turns with pauses, for one inspected villager or a crowd. No
  translation. The original Wander, Walk in place, Idle, Natural gestures,
  Pause, hair variants and LOD controls remain.

Checks: the 44-agent deterministic simulation asserts forward alignment on
every displacement, minimum spacing, finite blend values and limited yaw
velocity; a 12-second repeated turn drill verifies no translation, angular
progress and gait-clock advancement. Browser-mock controls also exercise
the single-character turn drill. All 22 existing model skinning checks and
native GLES shader compilation pass. No added model, texture, joint or GPU
draw call; mobile frame rate and subjective motion quality require device review.
