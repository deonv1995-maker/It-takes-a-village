# Alpha 11E.7c1 — child facial revision

Owner review found a dented appearance around the child's face. The first
child-specific shape combined local nose reduction, depth-dependent vertical
pull at the mouth, and forward cheek inflation. Despite positive Jacobian
determinants, those overlapping gradients pinched the facial silhouette.

The revised child uses a broad head-width curve, gentle cheek widening and
near-neutral nose/jaw deformation. Eye, eyebrow, lip and skin meshes follow
the same continuous mapping; the height, reduced leg proportion, enlarged
relative skull and age-specific gait remain. Existing adult and elder GLBs
remain unchanged. No source player art or live gameplay changes.

The automated test additionally checks the frontal face deformation's maximum
Jacobian condition number (<1.65) and depth-to-height coupling (<.03) in both
detail levels. The native gallery adds front and three-quarter close-ups of
each detail level. This is still a morph-derived child candidate, not a
separately sculpted final child face; hair and facial animation remain later
art-review work.
