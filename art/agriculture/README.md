# Agricultural Pack 01 — Alpha 06

Original mobile-first agricultural art kit, not a farming simulation. Seven distinct farm structures use the shared original architecture kit (see ../architecture/README.md). Fields are independent visual parcels, not buildings.

## Structures
| Asset | Visual function |
|---|---|
| Threshing barn | Tall thatched plank hall, cart-sized entrance, loft storage |
| Hilltop windmill | Tapered stone tower, cap, four static lattice sails |
| Raised chicken coop | Henhouse, nesting box, ramp and open run |
| Pigsty | Low lean-to shelter, open pen and trough |
| Cattle byre | Broad open-front masonry shelter and feeding trough |
| Stable | Individual stall entrances and dividers, visual hayloft |
| Sheepfold | Stone enclosure, gate opening and sheltered lambing area |

## Fields
The 2 m cell dimension is a working art convention, not a locked gameplay grid. `parcels.json` holds parcel coordinates, rotation, dimensions in cells, crop IDs and visual state. The manifest is generated from that data. `build_agriculture.py` generates eight deterministic GLBs: untilled, tilled, seeded, young green wheat, ripe golden wheat, harvested stubble, mature cabbage and mature carrot foliage. Each cell shares the original forest humus texture; furrows have physical ridges and vertex tint. Crop stems, folded leaves, wheat ears and cabbage heads are opaque geometry with one shared plain vertex-colour texture. No per-plant draw submission or gameplay entity. Cells instantiate in groups by model. Alternating 180-degree rotation keeps crop rows aligned while breaking repeats. Eight rectangular demo parcels (72 cells, 288 m² total experimental plot area) use this data; no fixed fields baked into the world.

`farm_benchmark.js` converts parcel definitions into render placements, shares clearing/terrain grading with the structure layer, and culls distant/off-camera field cells. Existing village and woodland routes do not load the farm models. The farm route is a stand-alone exhibition in the same benchmark renderer, not a final settlement map. Farm structures and plots are not player-placeable yet.

## Validation and limitations
- All seven new architecture GLBs and eight field cell GLBs imported in Blender and matched the manifest counts. Previews are real model renders; overview is a studio layout, not a browser screenshot.
- Previous architecture models and material textures retained byte-identical hashes. Check reproducible new asset hashes by rerunning both builders.
- Mocked runtime verifies 41 startup asset downloads, eight structure placements (including the existing farmhouse), 72 unique field cells, all eight visuals, field elevation, foliage clearance, open building and pen entries and absence of crop collision. Native GLES 3 shader compile/link succeeded. Mocked tests do not measure real GPU performance.
- Static sails, fixed doors, no farm animals, no upstairs or coop-ramp traversal, actual crop growth, season cycle, soil fertility, watering, planting, harvest, jobs, economy or inventory mechanics. More crop species, orchard and dedicated pasture visuals, distant crop/building LOD, device profiling and weather are future work. The crops are stylised first-pass models; visual density, colour and shape will be refined after real device testing.

## Rebuild
```sh
python tools/build_architecture.py
python tools/build_agriculture.py
blender -b -t 4 --python tools/render_architecture.py -- barn windmill chicken-coop pigsty cowshed stable sheepfold
blender -b -t 4 --python tools/render_agriculture.py
python tools/build_tree_preview.py dist --hosting
python tools/build_forest_benchmark.py dist
node tools/test_forest_benchmark.cjs dist forest
node tools/test_forest_benchmark.cjs dist village
node tools/test_forest_benchmark.cjs dist farm
python tools/test_forest_shaders.py dist/farm/index.html
```
