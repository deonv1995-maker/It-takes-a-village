# Alpha 11E.11 — individual upper-body motion

Feedback on 11E.10: positioning is improved, but repeated arm swings look
robotic. Villagers should lean into the step and make small independent
arm/hand movements rather than repeating the same ideal cycle.

A pure upper-body acting module (`npc_expression.js`) gives each actor a
stable seed based on its character key and instance index. Smooth low-frequency
signals produce independent swing amplitude, timing, elbow flexion, wrist
rotation and minor gaze variation. Intermittent one-sided arm/hand adjustments
use smooth finite envelopes, with no per-frame randomness or discontinuity.
Forward lean is weighted according to locomotion blend, cadence, and speed;
neck and head partly counterbalance it. It is deliberately modest.

The existing relaxed GLBs, lower-body gait, foot placement, clothing, hair
palette, locomotion, mobile LOD and shaders remain unchanged. The evaluator
composes the upper-body local quaternion offsets after idle/walk blending and
before hierarchical skinning. It never writes pelvis or leg tracks. Finger
poses remain fixed; no new skeleton or geometry is introduced.

The yard exposes a checked **Natural gestures** toggle, permitting a direct
comparison against the prior relaxed gait. Pause freezes the animation clock
and gesture envelope. The layer is applied in Wander, Walk in place, and Idle;
only forward lean is reduced to zero walking contribution during idle.

Checks: deterministic identities and distinct same-model motion, nonrepeating
consecutive cycles, bounded continuous motion across 44 actors for 20 seconds,
positive forward spine pitch, unmodified lower-body skin matrices, matching
both LOD outputs, pause/control integration and previous forest/locomotion
draw flow. No additional model or texture downloads, bone matrices, or GPU
draw calls; the individual pose computation adds CPU work. Actual phone FPS,
silhouette, and perceived fluidity remain user-device review items.
