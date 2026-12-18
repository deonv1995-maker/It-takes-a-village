# Tree Pack 01 — V2 refinement

Approved target: mobile browser. Renderer-independent glTF 2.0 binary assets; no final game renderer or camera is locked.

## Original tree concept
![Tree family concept](source/tree-family-concept.png)

## Rendered V2 models
![Rendered model lineup](previews/lineup.png)

| Tree | Near LOD0 triangles | Far LOD1 triangles |
| --- | ---: | ---: |
| Oak | 5,485 | 2,258 |
| Birch | 6,643 | 2,723 |
| Scots pine | 8,187 | 3,343 |

V2 refinement: added original painted bark source art, three repeat-conditioned JPEG bark textures, scale-aware bark UVs, roots that taper below the soil, and 16-bit indices. Major foliage clusters use stable individual seeds so lower LODs reduce the same cluster distribution rather than rerolling the crown. Artistic fidelity and mobile performance remain subject to testing; neither render is a screenshot of the full game.

## Reproducible asset and preview workflow

- Run `python tools/build_trees.py` with numpy/Pillow to rebuild GLBs, textures and manifest.
- Run `blender -b -t 4 --python tools/render_trees.py` to import/validate all six GLBs and render the per-model and lineup previews.
- Run `python tools/build_tree_preview.py` for an offline viewer, or `python tools/build_tree_preview.py dist --hosting` for a static deployment loading individual model files on demand.
- Browser viewer automatically displays a real offline-rendered image while a model loads or when WebGL 2 fails, with a manually selectable Rendered View.
- Original generation artwork is in `source/`; canonical game assets are in `models/`; the manifest records exact size, hashes, triangle counts and provisional trunk collider hints.
- Verification: all six V2 GLBs imported into Blender with expected triangle counts, per-model renders created, browser JavaScript syntax checked, and private asset studio published successfully. The environment could not execute the actual browser preview, so phone/WebGL functionality and forest-scale performance still require device verification. 
- Next proposed milestone: a walkable forest performance benchmark with mixed species, visual density and LOD testing. Additional game systems and procedural variants remain pending.

## Original image generation briefs

tree_concept:

Use case: stylized-concept. Original game asset concept artwork sheet for It Takes a Village, a realistic-proportioned painterly stylized 3D browser game, same warm handcrafted art direction as a lush temperate fairytale woodland. Three distinct mature tree species isolated in a clear neutral light warm-grey studio scene, arranged in three columns with equal ground line: far left an enormous mature European oak with curved ridged wide trunk, spreading irregular broad branches and dense irregular lobed green canopy; center an elegant slender silver birch, pale bark with dark horizontal markings, thin asymmetric branches and airy lighter lime-green foliage; far right a mature Scots pine with copper dark scaly bark, tall crooked trunk and asymmetric tapering tiers of dark evergreen needles. Roots, ground contact, bark and leaf clusters visually legible. Strong natural proportions, warm sage/fern and cool pine greens, painterly surfaces, realistic but simplified 3D geometry. Each tree entire silhouette visible with generous margins and gaps, deliberately distinct profiles, original designs, concept art for repeatable game models, no writing, labels, text, logos, people, background vegetation or watermark. Landscape wide.

foliage_atlas:

Use case: stylized-concept. Asset type: production cutout texture atlas for an original painterly stylized realistic mobile 3D game. On genuine transparent background, a clean horizontal strip of exactly three fully isolated separate flat foliage sprigs, equally spaced and each occupying one third of canvas with generous transparent margins on all sides, no overlap: left, mature oak broad leaf spray with 15-25 overlapping lobed leaves of sage, olive and warm green seen face-on, leaves tightly grouped in naturally irregular oval silhouette; center, birch spray with many smaller pointed triangular leaves of fresh lime and pale fern green, subtle twig, airy irregular silhouette; right, layered rich green Scots pine needle bough seen face-on with broad tapered silhouette and discernible elongated needle sprays. Soft hand-painted texture and mild natural shade variations, no dramatic specular, no cast shadows, no ground, no backdrop, no text, no logos, no frame, true transparent pixels around and between clusters. These will be individually cropped and placed many times as alpha-tested foliage cards in a 3D game. Wide horizontal 3:1 style composition.


### V2 bark artwork source

Use case: stylized-concept. Asset type: a production texture source atlas for original painterly stylized realism 3D trees in It Takes a Village. Create one wide rectangular image of three equal-width seamless-looking trunks' bark texture swatches, each filling its entire third of the image edge to edge with no labels or borders: LEFT, deeply furrowed weathered mature oak bark in earthy muted brown and grey with irregular vertical fissures and subtle mossy accents near crevices; MIDDLE, silvery creamy white birch bark with sparse black horizontal lenticels, peeling silver-grey plates and dark scarring; RIGHT, rusty copper-brown Scots pine bark with layered irregular scales, charcoal crevices, and muted ochre. Flat straight-on macro material reference, diffuse neutral lighting, no shadows or highlights, no trees as objects, no perspective, no edges of trunk, consistent texel scale, painterly handcrafted texture with believable natural material variation, no text, no logo, no watermark. Each value and pattern should read at distance and up close, game material reference.
