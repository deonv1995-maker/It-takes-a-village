# Alpha 11F.7 — five additional animal variants

Added domestic cat (grey Norwegian Forest Cat), domestic dog (shepherd-type), cougar (mountain lion), brown bear (grizzly), and red squirrel. These bring the static review catalogue to 24 variants, 13 farm/domestic and 11 wild. The choices of coat, breed, and scale were made for the art review; they are not final species/breed gameplay rules.

Like the approved 11F.6 pack, all five are independently sourced CC0-1.0 textured meshes. Source URLs and original SHA256 values are in the manifest. The existing asset preparation pipeline provides the established diffuse renderer format, independent LODs and grounded scene scale. The additions have near LODs of 5,499–12,000 triangles and far LODs of 1,800–4,000 triangles. The original 19 assets are unchanged.

Review placement definitions for the new assets are kept in `art/animal-master/review-placements.json`; both current yards use the existing renderer, navigation and terrain systems. Landmark selectors include each animal. The cougar source is mid-stride and squirrel is seated. These remain static models, without skeletal rigging, locomotion, dog/cat interactions, predators' AI, or animal gameplay integration. Real device FPS is unmeasured.

Build new mesh variants with `blender -b -t 4 --python tools/build_animal_master.py -- cat dog cougar bear squirrel`, then render using the same arguments with `tools/render_animal_master.py`. Use `tools/fetch_animal_master_sources.py` to recover the individual CC0 inputs by verified hash. Publish the gallery and test yards using `tools/build_animal_master_review.py`. 

Validation: both near/far LODs of each new mesh imported successfully into Blender; five actual game-mesh renders inspected. Both current yards passed the automated runtime benchmark with 13/11 animal types and all near/far, grounding, clearing, housing, and landmark checks. The 19 previous meshes were not rebuilt or changed.
