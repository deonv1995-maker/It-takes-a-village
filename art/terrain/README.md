# Terrain Pack 01 — ground and stone
Original material art created for the project's approved stylised realism/painterly woodland direction. Four engine-ready 256×256 repeating JPEG layers in order: humus, moss, trail, stone (approximately 2 m per tile). A fifth technical derivative combines moss and stone for textured boulders. Source artwork retained in `source/ground-material-sheet.png`; overlapping edge conditioning preserves the repeat. Ground material resolution is an experimental mobile choice, not a final budget.

## Models
| Asset | Triangles |
|---|---:|
| Loose stone | 48 |
| Slate | 48 |
| Boulder | 88 |
| Moss-covered boulder | 88 |
| Fractured outcrop | 128 |
| Pebble cluster | 168 |

Opaque geometry, 16-bit indices, GLB 2.0, Y-up metres, embedded material textures, deterministic mesh seeds. Collider radii are conservative benchmark hints only; final harvest/simulation definitions are not implemented. `manifest.json` records scale, range, size, weight, collider radius, model paths and checksums. `previews/` contains Blender renders of actual GLBs.

## Rebuild and validate
```sh
python tools/build_terrain.py
blender -b -t 4 --python tools/render_terrain.py
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
node tools/test_forest_benchmark.cjs dist
python tools/test_forest_shaders.py dist/forest/index.html
```
The final command is optional Linux native GLES 3 shader validation, not a WebGL browser test. Browser preview supports a rendered gallery even without GPU capability. Mobile GPU performance remains to be measured.

## Original texture generation brief
Built-in image generation, 19 December 2026. Prompt:

Use case: stylized-concept. Asset type: a production 2x2 ground surface albedo texture sheet for original mobile-browser woodland adventure It Takes a Village. Exact square canvas, four equal square quadrants flush edge-to-edge, no gutters, no text, no labels, no border. Top left: forest floor brown humus with subtle tiny scattered russet leaf litter and bark chips. Top right: soft olive green mossy grass floor, moss blades and ochre earthy interstices. Bottom left: weathered compact sandy ochre dirt trail, tiny irregular grey pebbles and fine texture, mostly bare. Bottom right: natural grey-brown weathered slate/granite with broken microfractures, mottled grey-green mineral surface and faint lichen, no large boulders. Each quadrant must independently resemble a seamless repeatable 2m x 2m orthographic surface plane, perfectly overhead, flat albedo only, consistent scale, diffuse light, no perspective, no hard shadows or lighting gradients. Art direction stylized realism, subtle hand-painted tactile brushwork, rich natural restrained earth and moss colors, not cartoon, no outlining, original assets. No objects protruding off plane. Each quadrant fills exactly 50% width and height and material transition at the midpoint is abrupt.
