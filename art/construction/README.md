# Alpha 10D — progressive construction art
Three original base architectural recipes share six states:

| State | Visible content | Traversal policy |
| --- | --- | --- |
| Blueprint | Opaque footprint, bay lines and entrance markers | Terrain passable; no floor or wall colliders |
| Foundation | Masonry course, floor and entrance steps | Walkable raised floor, no wall collision |
| Frame | Existing timber wall bays and bracing | Conservative wall collision with real entrances retained |
| Walls | Alternating infilled bays | Wall collision and entrances retained |
| Roof | Closed walls, roof framing and chimney where applicable | Wall collision and entrances retained |
| Complete | Original fully finished building | Original architecture collision and floor metadata |

Supported families are the Hearthside cottage, original open-front workshop prototype, and original storehouse prototype. Each uses five new stage-specific GLBs and its existing finished asset; the three completed GLBs and metadata regenerate byte-identically to the pre-stage builder. No separate hand-matched final geometry is maintained. Recipe dimensions, openings, floors, and timber bays come from the existing architecture generator. Stage recipes define the gallery families and yard arrangement; the construction manifest is generated. Each stage has a stable identity, model path and triangle count. Frame collision intentionally uses conservative whole-bay blocking rather than simulating each brace individually.

## Rebuild and review
- Run `python tools/build_construction.py` to regenerate incomplete GLBs and manifest.
- Render actual GLB previews with `blender -b -t 4 --python tools/render_construction.py` (see script options).
- Build the hosted benchmark with `python tools/build_tree_preview.py dist --hosting` and `python tools/build_forest_benchmark.py dist`.
- `/construction-gallery/` compares all 18 states without WebGL2. The three independent yards (`/construction/`, `/construction-workshop/`, `/construction-storehouse/`) use the existing benchmark renderer with no gameplay dependency.
- Run `node tools/test_construction_gallery.cjs dist` and `node tools/test_forest_benchmark.cjs dist construction` (also construction-workshop, construction-storehouse).

Art only: no resource costs, job progress, building placement or simulation. Later building families (including complex civic and agricultural buildings) need corresponding stage adapters. No mobile device frame timing or architecture LOD policy has been established.
