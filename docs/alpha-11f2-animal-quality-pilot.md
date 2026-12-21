# Alpha 11F.2 — original farm-animal quality pilot

The supplied animal reference images establish art direction, not assets to copy: natural silhouettes, leg and head anatomy, realistic regional coat colour, distinct eyes/nostrils and feet, and subdued texture. Aim between anatomically realistic and mobile-friendly stylized realism, not rounded toy-like prototypes.

Start with one original chestnut horse, since the proportions and joints make a meaningful quality test. The procedural sculpt merges torso, neck, skull, lower jaw, shoulder, hindquarters and all four legs into a continuous surface; ear, eye, mane, tail and hoof details are separate geometry within the single-material mesh. The pilot includes two static LODs and an isolated texture atlas, with the existing authoring/GLB pipeline. Both LODs share dimensions and compare in the existing renderer.

Do not replace the stable livestock or wildlife catalogue until a pilot is visually approved. The isolated gallery and review yard compare the original bay horse and new chestnut horse. This is intentionally not an animation/rig release; anchors are placeholders for the later deformation rig. The reference quality is a target, not a claim of achieved photorealism. Next gates: adjust silhouette and facial details as needed, test on mobile, then reuse the anatomical workflow for cows, goats, sheep, pigs, poultry and wildlife with distinct species silhouettes and coat variants.

Build from repository root: `python tools/build_animal_quality_pilot.py`; `blender -b -t 4 --python-exit-code 1 --python tools/render_animal_quality_pilot.py`; `python tools/build_animal_quality_review.py <studio-dist>`; `node tools/test_forest_benchmark.cjs <studio-dist> animal-quality`.
