# Alpha 11F.4 — silhouette-first equine rebuild

The user supplied finished and untextured low-poly animal references to clarify that a correct horse silhouette matters before texture fidelity. Treat these as anatomy/style direction only; do not trace or duplicate the pictured assets. This version is original, using a new continuous barrel-to-neck profile, broader cheek and blunt muzzle, defined shoulders and haunches, joint landmarks, grounded hooves and irregular white stockings. The mane is placed against the sampled surface of the actual fused model instead of approximated crest coordinates.

Review shape in clay and coat renders against the prior 11F.3 mesh and current woodcutter, at native scale. Near and far meshes preserve the existing single-material static renderer. This is a review gate, not a rig or final herd-performance release. Future work needs anatomically verified muscle details, texture painting, deformable topology/rigging and actual mobile testing; keep current NPC behavior and existing assets unchanged.

Build: `python tools/build_equine_anatomy.py`; `blender -b -t 4 --python-exit-code 1 --python tools/render_equine_anatomy.py -- <studio-dist>`; `python tools/build_equine_anatomy_review.py <studio-dist>`; `node tools/test_forest_benchmark.cjs <studio-dist> equine-anatomy`.
