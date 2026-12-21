# Alpha 11E.7a — NPC wardrobe candidate

Six adult profession variants are generated from the immutable approved male and
female pilot masters. The established character catalogue owns profession
palettes, stature and build; the NPC recipe maps role IDs to source masters and
wardrobe cuts. The shared 17-joint pilot rig and idle/walk gait are reused,
rather than introducing a second skeleton or animation pipeline. Bind against
original semantic vertex colors before dyeing garments. Additional vest and
apron surfaces follow the source tunic; their geometry alone is decimated to
meet the LOD budget. Original master geometry and atlas are retained.

| Role | Wardrobe | Local LOD0 / LOD1 triangles |
| --- | --- | --- |
| Woodcutter | Two-panel vest | 12970 / 6404 |
| Blacksmith | Bib apron with straps | 12860 / 6115 |
| Fisher | Tunic | 12479 / 5913 |
| Farmer (woman) | Existing apron, role palette | 12845 / 6407 |
| Herbalist | Existing apron, role palette | 12845 / 6407 |
| Seamstress | Existing apron, role palette | 12845 / 6407 |

## Reproduction and review

From repo root, with Python (NumPy, SciPy, Pillow) and Blender available:
```sh
python tools/build_npc_pilot.py
python tools/test_npc_pilot.py
blender -b -t 4 --python-exit-code 1 -P tools/render_npc_pilot.py
```
The generator writes the manifest and rigged GLBs under art/npc-pilot; previews
show both neutral LODs and a sampled walk pose. CI packages the candidate files
without adding these binaries to the runtime. Tests verify source provenance,
mesh budgets, source topology, skin weights, UV and color validity, and
animation-cycle endpoints. Local Blender 4.3.2 imported all 12 rigged models,
checked bone and triangle counts, and rendered the previews.

## Scope and remaining work

This is an art-pipeline candidate, not an NPC runtime integration. No live game
systems, save state, AI, or player assets change. Sampled poses are not an
exhaustive animation/cloth review. Female variants still share an apron
silhouette, and face and hairstyle variety, alternate clothing silhouettes and
separately authored elder/child anatomy remain later work. Mobile frame time,
memory usage, and LOD transitions must be tested after runtime integration.
