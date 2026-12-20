# Alpha 11E.1 — character anatomy pilot (review only)

Two separate static character studies; **not** a replacement for the existing NPC or animation catalogue. Both use a CC0 MakeHuman anatomical base and morphs, eyes, brow and hair assets (see `source/LICENSE.ASSETS.md` and pinned content hashes). The clothing, atlas layout and processing are original project work. The recovered source package did not retain upstream revision URLs; source hashes pin the exact inputs for reproducible builds, but provenance URLs should be completed before broader rollout.

Build from repository root using `python tools/build_character_pilot.py` (NumPy, Pillow, Blender on PATH), then `blender -b -t 4 --python-exit-code 1 -P tools/render_character_pilot.py`. Build the review gallery after the normal studio root exists with `python tools/build_character_pilot_gallery.py dist`. Run `python tools/test_character_pilot.py`.

- Both static models have one atlas/material, metres, +Y up, +Z forward, grounded bounds, named semantic anchors and two LODs within the existing near-character triangle limit. The gallery exposes actual GLBs and native-model renders.
- The anatomy is improved, but the sleeve and boot joins, collar, belt fit, garment folds and hair geometry require another pass. No skinning, weights, deformation testing, or phone profiling is claimed. The low LOD is a decimated review mesh, not a deformation-ready asset.
- Do not move these into the stable character catalogue, yard or animation sources until the art quality and deformation gates in `docs/character-art-direction.md` are satisfied. Keep the existing animation/AI and renderer interfaces intact.
