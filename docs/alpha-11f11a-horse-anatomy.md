# Alpha 11F.11a — horse anatomy correction

User review identified inverted front knees and unnatural grazing/drinking. Retain the approved horse GLBs and previous studio routes; publish the corrected review as horse-motion-4.

The previous two-link solver used the same signed bend pole for fore and hind legs. The updated solver uses a forward-projecting fore carpus (hoof folds back) and rear-projecting hind hock, while keeping each limb independent. Both near and far LOD are tested for anatomical sign in walk, trot, canter and gallop. No alteration to gait cadence or the original assets. Rear uses the same foreleg solver during takeoff/landing.

Feeding uses integrated cervical arc frames along the original neck rather than rigidly rotating a single segment. The skull pivots independently at the poll; the head sweeps subtly, with a small authored lower-jaw deformation during grazing. A sequential foreleg step creates a staggered stance. The horse holds the feeding posture, then raises its head. The grazing muzzle targets ground; drinking targets a 0.15 m water plane in a simple inspection trough, shared by WebGL and native preview. This is visual only, with no animal AI, actual water or grass consumption, terrain-aware IK, or production skeletal rig.

Tests: node tools/horse-motion/test.cjs. For both LODs the test checks the signed limb bend throughout steady gaits, motion reach, deformation, and actual mesh muzzle elevations while feeding against ground and water. Source assets and prior studio are unchanged. The clip renderer uses the same evaluator. Browser/mobile FPS not measured.
