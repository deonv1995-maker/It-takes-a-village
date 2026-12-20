# Alpha 11E.1 — character anatomy pilot (review only)

Two separate static character studies; **not** a replacement for the existing NPC or animation catalogue. Both use a CC0 MakeHuman anatomical base and morphs, eyes, brow and hair assets (see `source/LICENSE.ASSETS.md` and pinned content hashes). The clothing, atlas layout and processing are original project work. The recovered source package did not retain upstream revision URLs; source hashes pin the exact inputs for reproducible builds, but provenance URLs should be completed before broader rollout.

Build from repository root using `python tools/build_character_pilot.py` (NumPy, Pillow, Blender on PATH), then `blender -b -t 4 --python-exit-code 1 -P tools/render_character_pilot.py`. Build the review gallery after the normal studio root exists with `python tools/build_character_pilot_gallery.py dist`. Run `python tools/test_character_pilot.py`.

- Both static models have one atlas/material, metres, +Y up, +Z forward, grounded bounds, named semantic anchors and two LODs within the existing near-character triangle limit. The gallery exposes actual GLBs and native-model renders.
- The anatomy is improved, but the sleeve and boot joins, fine belt fit, garment folds and hair geometry require another pass. No skinning, weights, deformation testing, or phone profiling is claimed. The low LOD is a decimated review mesh, not a deformation-ready asset.
- Do not move these into the stable character catalogue, yard or animation sources until the art quality and deformation gates in `docs/character-art-direction.md` are satisfied. Keep the existing animation/AI and renderer interfaces intact.

## Alpha 11E.1a — neckline and tunic clearance

The owner identified a raised collar ring and the apparent upturned lower robe in the live mobile preview. A separate collar surface and inward-wound garment rings caused the visible fitting/lighting artifacts; cloth simulation would not correct them. The upper shell is now clipped to clean neck and sleeve boundaries, the male tunic shares its clipped waist vertices with a downward extension, and the belt fits that cross section. Both LODs are regenerated; trousers and boots have controlled overlaps. No cloth simulation or gameplay/rig changes. Static render and winding regression checks gate the isolated pilot.

## Alpha 11E.2 — female master review

The male pilot approved after 11E.1a is retained byte-for-byte. The female dress now extends from the actual fitted torso boundary, rather than a disconnected skirt ring. The linen apron samples the dress surface; the belt is fitted to the waist, and neckline/cuff color is integrated into the garment surface. Both female LODs and the four view renders are regenerated. `python tools/build_character_pilot.py pilot-woman` and `blender -b -t 4 --python-exit-code 1 -P tools/render_character_pilot.py -- pilot-woman` allow isolation of an approved character from further work. See the first-person parity requirements in `docs/character-art-direction.md`. Still static review, not an approved rig or animation replacement.

## Alpha 11E.2a — LOD hair crown correction

The owner reported two scalp-colored openings in the female interactive LOD1 viewer. Native GLB rendering reproduced both openings from the elevated front camera; LOD0 did not show them. The original hair crown is a connected 600-triangle shell, now separated from braid/strand cards and protected from decimation at both levels. A build assertion guards its exported triangle count. The braid remains reducible and the female stays under the near/far review budgets. Native elevated-front crown renders of both actual LODs are included in the studio; full-body LOD1 fallback renders now match their selected LOD. Approved male GLBs remain unchanged. Other hair styles require the same coverage test before rollout; this does not replace animation/deformation or phone performance testing.
