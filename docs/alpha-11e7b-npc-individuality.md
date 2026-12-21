# Alpha 11E.7b — adult character individuality

This separate candidate pack derives both LODs from the 11E.7a profession
wardrobe models. It does not modify the approved pilot bodies, player tools,
11E.7a assets, animation, or live game systems.

Role recipes specify localized facial/jaw and torso contour morphs with bounded
influence. Face features and garment layers follow the same smooth spatial warp;
normals are transported using the inverse transpose of its local Jacobian.
Geometry changes do not modify any skeleton, joint anchor, skin or animation.
Where hair is replaced, retained vertices retain their original skin weights;
new hair/cap accessories bind rigidly to the head. The original embedded atlas
and existing animation data are copied byte-for-byte.

| Role | Appearance |
| --- | --- |
| Woodcutter | Swept hair, lower-face stubble, stronger jaw |
| Blacksmith | Bare scalp, heavy stubble, fuller chest and waist |
| Fisher | Original close-fitting wool cap, narrow jaw and slight build |
| Farmer | Original coiled bun over retained hair crown, fuller hips |
| Herbalist | Shortened braid, narrow cheeks, slight build |
| Seamstress | Tied braid, tapered waist |

Build and test from the repository root:
```sh
python tools/build_npc_pilot.py
python tools/test_npc_pilot.py
python tools/build_npc_individuality.py
python tools/test_npc_individuality.py
blender -b -t 4 --python-exit-code 1 -P tools/render_npc_individuality.py
```
The automated test checks both LODs, mesh and skin validity, provenance, exact
skeleton and animation sample parity, preserved clothing index order and
texture bytes. Native import validates the GLB rig and triangle counts; review
shows front and rear head closeups, near/far detail, and a sampled walk pose.

These are adult candidates, not six independently sculpted characters. Female
faces and clothes still derive from the same anatomy and wardrobe source.
Short facial hair is vertex tint, not sculpted beard strands. Elders and
children require separate anatomy and are intentionally deferred; actual phone
rendering, animated hair/garment clearance, individual identity persistence and
NPC runtime integration remain unverified.
