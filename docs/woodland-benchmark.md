# Woodland Testing Ground — Alpha 03

A deliberately limited, walkable mobile-browser benchmark for the V2 oak, birch and Scots pine GLB assets and Vegetation Pack 01. It is not the final world map or game renderer.

## Features
- Fixed deterministic tree distribution, three adjustable densities (80, 160, 240 trees), varied tree scale and rotation.
- Touch movement joystick, drag-to-look, desktop keyboard movement, reset position and simple trunk-cylinder collision.
- Procedural terrain and winding trail for scale and navigation testing. Alpha 03 replaces the placeholder color with four repeating original ground surfaces.
- Shared model textures by species; per-species and per-LOD instanced draw groups; 19 m near-detail threshold, 73 m render-distance threshold and coarse view-direction culling. These values are experimental, not locked game budgets.
- Frame-rate readout, submitted trees, estimated submitted triangle count including terrain, and draw calls.
- Hosted as a separate route in the existing private asset studio. The previous Tree Studio and rendered-view fallback remain available.

## Rebuild
```
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
node tools/test_forest_benchmark.cjs dist
```

The first command copies the actual canonical GLBs and rendered previews; the second builds the benchmark and adds its link to the Tree Studio. The last command runs a mocked WebGL/browser environment to verify loading of all six GLBs, first frame submission, controls and deterministic generation of 240 candidate trees. This is a control-flow test, not a real GPU test. JavaScript syntax checks and private site publication succeeded; actual Android browser rendering and performance still require device review.

## Next
Test performance at all three densities and check visibility, silhouette, LOD transitions, navigation and resource use on representative mobile hardware before adding more tree or vegetation families. Use measured results to refine triangle counts, transparency overdraw, and distance/quality settings. No gameplay architecture is committed by this benchmark.

## Alpha 02 addition — forest-floor assets
- Nine actual GLB vegetation/debris assets and rendered gallery. See [Vegetation Pack 01](../art/vegetation/README.md).
- Separate ground cover setting: off, 700, 1,800 (default), 3,600. Seeded placements use approximate shade, path proximity, elevation and slope; avoid trail core and trunks. Includes varied asset scale and rotation, species-specific distance cutoffs and subtle plant sway.
- Rebuild vegetation before updating the hosted benchmark: `python tools/build_vegetation.py`; render previews with Blender as described in the pack README; then run the existing hosted studio and benchmark build steps.
- The updated mocked test loads all 15 GLBs, verifies the cover toggle and complete deterministic candidate set, and exercises input and draw submission. It is not a GPU benchmark. Actual mobile frame rates, alpha overdraw and visual review remain open.
- Next: review the forest cover balance on device and produce the rocks and terrain materials pack.

## Alpha 03 — natural ground and rocks
- The ground uses one WebGL2 texture array, four 256×256 mipmapped repeat layers (approximately 2 m per tile), macro-scale color variation, a smooth irregular trail edge, and slope/patch-driven exposed stone. No normal map or extra render pass yet.
- Six original opaque rock models (48–168 triangles each), two shared material textures, and 420 seeded instance candidates with per-type distance culling, tree/trail avoidance and large-rock cylindrical collision hints. Small rocks are decorative, not harvestable.
- Ground detail checkbox compares the original procedural ground with the textured ground and rocks. Existing tree and cover controls remain.
- Rebuild with `python tools/build_terrain.py` and `blender -b -t 4 --python tools/render_terrain.py` before the existing hosted build steps. Run `node tools/test_forest_benchmark.cjs dist` (25 asset downloads, density/cover/detail controls, trail clearance, first-frame submission) and optional Linux native shader compilation: `python tools/test_forest_shaders.py dist/forest/index.html`.
- Verified actual GLB imports and triangle counts, byte-identical regenerated GLBs/materials, successful GLES 3 shader compile/link, mocked renderer control flow and rendered gallery in cloud browser. The cloud browser cannot initialize WebGL2; therefore actual interactive GPU rendering and frame rate remain unverified on this environment. No performance estimate based on mocked FPS.
- Next milestone: a small modular building kit and an inhabited settlement art benchmark. Water, terrain relief/lighting and performance profiling remain open; no gameplay or final renderer decisions are implied.

## Alpha 04 — separate village test

The same shared renderer now builds `/forest/` (Alpha 03, empty optional scene) and `/village/` (Alpha 04, authored scene). The forest seed, density settings, ground materials and controls are preserved. The village route loads six additional packed assets and seven placements defined by the architecture manifest. A clearing excludes trees near buildings; floor/rock/vegetation placement respects local footprints. Wall collision intervals preserve real openings, and walking inside interpolates the camera to the raised plank floor. See [Architecture Pack 01](../art/architecture/README.md).

Validate both routes with `node tools/test_forest_benchmark.cjs dist forest` and `node tools/test_forest_benchmark.cjs dist village`; the village test verifies asset downloads, all placements, doorway passage, wall blocking, floor elevation and clearance. Native shader compilation remains an optional Linux build check. This is not a final map or gameplay system. The gallery shows individual actual GLB renders plus a separately rendered studio layout, not a WebGL screenshot. Phone performance and touch feel still need testing.


## Alpha 05 — residential family

The village preview adds three residences (ten scene placements, nine distinct architecture models, 34 total startup downloads); original forest stays at Alpha 03. Floor-zone unions support nonrectangular buildings and entrance platforms, shared by terrain clearance and walking floor detection. Automated mocked checks verify ten placements, original cottage collision, family/manor entries, farmhouse main/wing doors and connecting passage, correct wing floor, and no floor in the L-shaped cutout. Native GLES 3 shaders compile and link. Real mobile rendering and frame pacing have not been measured. The manor upper level is visual only. No architecture LODs or final game systems have been implemented.

## Alpha 06 — agricultural testing ground

New separate `/farm/` benchmark includes the seven agricultural structures, existing farmhouse and eight plots containing 72 independent modular cells. The farm module reads semantic parcel/crop definitions and batches cell visuals by model; field grading and clearing share the village terrain pipeline. The two earlier routes retain their original model load counts and scene layouts. Forest and village mocked tests pass unchanged in intent; farm tests verify unique cells/stages, near-surface tile placement, structure entries, wall collision, world cover clearance and absence of crop obstacles. Shader links natively in GLES 3; no real phone frame timing is available. See [Agricultural Pack 01](../art/agriculture/README.md).

## Alpha 07 — production district and riverside

New `/production/` route: nine original workshop and waterside models, no agricultural model downloads (34 total model/texture startup requests). Optional `SCENE.water` descriptor drives shared terrain carve, stream surface, cover exclusion and water collision; a single 120-triangle opaque ribbon is drawn using procedural travelling ripples and view-dependent colour, with no expensive reflection target. Existing three routes receive no water data and retain original terrain/draw behavior. Dock anchors override ground grading, use two elevated walkable floor zones and support traversal above otherwise blocked water. Landmark selector jumps between workshop lane and dock for easy mobile art review. See [architecture pack](../art/architecture/README.md). Native GLES 3 compilation and mocked flow tests passed; actual WebGL2 render and mobile performance not yet measured.

## Alpha 08 — village centre

New `/town/` route uses the shared renderer and eight authored placements (seven new civic GLBs plus existing well, 33 total startup requests). Optional `SCENE.grade` introduces a level graded rectangle with smooth outer blending for adjacent paved ground and building footprints. Scenes without it preserve existing grading. Landmark shortcuts allow quick inspection of the approach, square, hall and chapel. Town-specific mocked tests verify entrances, tavern passage, open market aisle, square surface, well collision, vegetation and rock exclusion, grade and reset. Gallery at `/town-gallery/` includes real Blender model renders and inspection-only roof cutaways. No gameplay or final world-layout decision, mobile FPS measurement, or architecture LOD is implied. See [architecture pack](../art/architecture/README.md).

## Alpha 09 — infrastructure and crossings

The new `/infrastructure/` benchmark adds 15 placements (9 unique new architecture models) on a level site with a carved river. Both bridges use explicit walkable floor zones and collision rails; optional local `riseZ` ramps share the existing floor query. Water remains blocked without a floor-supported crossing. Gatehouse passage, modular straight/corner/end seam collisions, storage entrances, bridge ramps, all 73 sampled centres of each deck, shortcut clearance and terrain/cover exclusions are checked by the mocked runtime. Existing routes do not have sloped zones and preserve their original behavior. A separate `/infrastructure-gallery/` supplies actual model renders even without WebGL2. Tower upper deck and ladder are visual; no working construction, gates or storage systems, and no measured phone FPS yet.

## Alpha 10A — furnished homes

The optional `/interiors/` route assembles fourteen original prop types (19 placements) with the existing two houses, 21 total placements. The separate `/interior-gallery/` provides 14 actual asset renders and two inspection cutaways, with standalone GLB downloads. The shared renderer, existing architecture and preceding routes remain unchanged in behavior. The manifest generated by `tools/build_props.py` resolves parent floors and surface anchors into renderer transforms; the interior test checks door and aisle clearance, bed/cupboard/table collision, rug and floor traversal, supported candle/lantern/pot, firepit and ground-cover clearance, and shortcut destinations. This is static visual preproduction, not functional furniture or lighting; real phone FPS is not measured. See [interior pack](../art/props/README.md).

## Alpha 10B — outdoor village details

New `/outdoors/` route uses 15 standalone prop models, three existing buildings and 29 authored scene placements (26 props), with the same terrain, shared renderer, controls and material library. Floor-origin GLBs use ground height and independent collision footprints; laundry gaps and high lantern/sign overhangs are not treated as solid ground-level boxes. The `/outdoor-gallery/` route includes actual model renders, a studio overview and three isolated yard inspection views. Mock tests verify all 15 model types, all placements, expected grounding, door approaches, main lane clearance, solid props, washing line gap, post clearance, cover avoidance and shortcuts; the prior seven routes remain unchanged in intent. No final map, interactive storage, animation, light simulation or real phone FPS. See [outdoor kit](../art/outdoor/README.md).

## Alpha 10C — equipment and resource yard

The new `/equipment/` route adds 30 standalone models and two existing workshops. A 38-instance authored scene contains seven automatically packed workbench displays, with 26 resting items attached to model-derived top surfaces, and three other independent stations. Model-space grip and working-point anchors exist for all twelve handheld tools, separate from physics/gameplay. The `/equipment-gallery/` route includes actual rendered GLBs and seven display views. Tests check all downloads/placements, within-bounds hand anchors, non-overlapping exhibit rectangles, transform and surface-height correctness, station collision, workshop approaches, lane clearance, vegetation exclusion and shortcuts. The previous eight routes preserve their layouts and rendering logic. This remains static visual preproduction; no player equipment, interaction, animation or measured real mobile FPS. See [equipment pack](../art/equipment/README.md).

## Alpha 10D — progressive construction art

Three independent yards (/construction/, /construction-workshop/, /construction-storehouse/) compare the six visual stages side by side; each contains six placements and 31 startup downloads. The existing renderer consumes each stage's floor and collision metadata; a non-solid blueprint and traversable foundation precede the conservative framed wall collision, maintaining real doorways in later stages. The three original completed models remain unchanged, and all incomplete buildings are generated from the same architecture recipes. /construction-gallery/ provides a family selector, stage slider, previous/next buttons and actual rendered GLB previews, including downloads, without needing WebGL2. Mocked tests cover all three yards and all 18 inspector states. This is not a construction gameplay system and real device FPS remains unknown. See [construction art](../art/construction/README.md).

## Alpha 11A — wildlife observation meadow

The /wildlife/ route provides fourteen authored static instances across eight model variants (a stag and doe plus six other species). Both LODs load at startup (41 total model/texture downloads), and the scene chooses the lower-detail group after 12m while preserving instancing and the existing draw pipeline. The shared optional sceneModels/sceneLOD functions default to the existing single-model path. Observation shortcuts can optionally set pitch, allowing smaller animals to be viewed from standing height without altering previous shortcut behavior. Static animal art is deliberately non-solid; no NPC/AI, navigation, player hunting or animal collision is implied. Tests exercise both LOD selection paths, all placements and shortcuts, ground/cover clearance, and all previous routes. Native GLES shader and Blender import checks pass; actual WebGL2 and phone performance remain unmeasured. /wildlife-gallery/ includes 17 model-render images and 16 GLB downloads. See [wildlife pack](../art/wildlife/README.md).

## Alpha 11B — livestock observation farm

The /livestock/ route has 19 posed livestock instances and six reused agricultural building instances (5 unique structure types). It shares the animal catalogue, preview and validation helpers with the /wildlife/ route; existing wildlife assets and manifest regenerate byte-identically. With both LODs for 11 livestock variants + the 5 building GLBs, the scene has 52 startup downloads. Both animal scenes use the existing 12m distance switch and instanced rendering. The shared runtime checks all species at near and distant positions, ground clearance, non-solid exhibit poses, and access to the six building entrances. Six observation shortcuts set camera pose while preserving normal touch movement. No new gameplay architecture, rigging, dynamic animal behavior or actual mobile GPU profiling is implied. The /livestock-gallery/ mobile gallery offers actual model renders, side profile and both GLB detail levels, even without WebGL2. See [livestock pack](../art/livestock/README.md).

### Alpha 11C — Character inspection yard

The character yard adds twelve static world meshes, each with near/far LOD and a non-solid authored ground placement. The same mobile input, scene startup, terrain, vegetation, renderer and distance LOD system are reused; hands are gallery-only, not world submissions. Image previews and download links are independently available without WebGL; real mobile GPU measurement remains outstanding.

## Alpha 11D.1 — animation gallery

The image-first /animation-gallery/ route previews twelve native-rendered loops from four derived skinned models and supplies both GLB detail levels. It does not extend the static WebGL renderer or introduce a separate live renderer. Original observation routes remain static. Tests validate joint weights, bind poses, unchanged source attributes, clip channels and timing; native Blender imports verify both detail models. Real mobile animation integration and performance remain unmeasured.
