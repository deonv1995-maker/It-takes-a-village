# Character Pack 01 — Alpha 11C

Twelve original static human presets and four separate first-person arm poses. This is a stylized natural-proportion artwork pass, not an animated character controller.

## Authoring and integration
- `recipes.json` is the source of stature, body build, age, jaw, pigmentation, hairstyle, clothing shape, sleeves, and palette. `tools/character_geometry.py` composes these data into a shared anatomy. Garments and facial features are mesh components in one opaque vertex-coloured material. The neutral texture is embedded inside each GLB, so each download stands alone.
- World models have two distance LODs, ground at Y=0 and face +Z. Semantic pelvis, spine, neck, head, eye, shoulder, elbow, wrist, palm, hip, knee, ankle and foot points are authored references, not bones.
- First-person arm poses include both sides, open and curved grip. They use local ungrounded coordinates, grip origin [0,0,0], handle axis +X and palm normal +Y, matching the existing equipment manifest. The forearm runs toward -Z; sleeves conceal the off-camera joint. Static axe alignment is illustrated, not a collision or animation solution.
- Do not use the static first-person mesh as a world NPC mesh. Do not add these pose anchors as a competing gameplay inventory system.
- The yard uses the existing scene renderer, 12 individual exhibits and distance-based LOD. The image-first gallery has age filtering, actual face detail, independent hand poses and GLB downloads. The gallery does not require WebGL.
- No live character customizer, skinning, animation, AI, dynamic clothing, facial animation, collision or measured mobile FPS yet. Rigging/animation are the next production stage; the stylized face and outfit intersections remain candidates for artistic refinement.

## Reproduction

```sh
python tools/build_characters.py
blender -b -t 4 -P tools/render_characters.py
python tools/build_tree_preview.py DIST --hosting
python tools/build_forest_benchmark.py DIST
python tools/test_characters.py DIST
node tools/test_forest_benchmark.cjs DIST characters
```
