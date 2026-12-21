# Alpha 11E.7c — age diversity candidate

Five separate age studies derive their topology and source weights from the
approved pilot anatomy, not the profession packs. The age profile is a
continuous nonuniform anatomical morph that also transforms anatomical
anchors and clothing. The same normalized curves drive both LODs. New
bind matrices are calculated from age-specific anchors; existing joint names,
parent relations and source vertex weights are preserved. Normals are
transported by the local inverse transpose; validation rejects inverted
deformation fields.

| Study | Height | Proportion/motion emphasis |
| --- | --- | --- |
| Young adult man | 1.73 m | Slight build, neutral movement |
| Young adult woman | 1.62 m | Slight build, neutral movement |
| Elder man | 1.68 m | Forward posture, silver hair, facial folds, shorter stride |
| Elder woman | 1.58 m | Forward posture, silver hair, facial folds, shorter stride |
| Village child | 1.23 m | Shorter legs, proportionately larger head, rounder cheeks, shorter facial features |

The child head-to-height segment is approximately 20.6% and hip-to-ground
46.7%; this is a nonuniform proportion study, not a uniformly scaled adult.
Elder and child stature and clothing colours follow the existing catalogue.
Elder skin and silver hair details are baked into a single atlas generated from
the dense source and reused byte-for-byte on both LODs. Non-elder atlases are
unchanged. Existing hair silhouettes and fully clothed source wardrobe remain
for the first age candidate; catalogue-specific hats/shawls are not yet new
meshes. The child uses the clothed male pilot as a neutral study.

The shared analytic gait now accepts optional stride/lift/drop/arm-swing
parameters. Its original default poses were compared with the preceding
implementation at 25 samples of idle/walk for both approved master rigs;
all outputs were exactly equal. New age gait parameters and time are
isolated to the age pack, without a second foot solver or runtime changes.

```sh
python tools/build_npc_ages.py
python tools/test_npc_ages.py
blender -b -t 4 --python-exit-code 1 -P tools/render_npc_ages.py
```

The independent test checks both LODs, provenance, exact source topology and
skin weights, anchors, relative proportions, identical within-age atlases,
animation cycle endpoints and default gait compatibility. Native renders
show full figure, side, face, lower detail, sampled walk and a physically
scaled lineup.

These are morph-derived art candidates: not medical anatomical models, not
independently sculpted age meshes, and not final face or garment styling.
Child and elder anatomy call for further art review and potentially different
source sculpts. No NPC lifecycle, ageing simulation, game integration, cloth
physics or mobile frame-time verification is claimed.
