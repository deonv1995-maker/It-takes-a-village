# Tree Pack 01 — Initial 3D asset pass

Approved target: **mobile browser**, selected by the project owner on 18 December 2026. This pack uses renderer-independent glTF 2.0 binary assets (GLB); no game renderer or gameplay architecture is locked.

## Original concept

![Tree family concept](source/tree-family-concept.png)

## Rendered models

![First pass rendered 3D models](previews/lineup.png)

This is an actual rendered lineup, not the original concept. The model silhouettes and foliage are initial approximations; bark texture fidelity and branch/root shapes still need further refinement against the master artwork. Generated leaf artwork provides a reusable cutout atlas; geometry and bark texture production are deterministic.

| Tree | LOD0 triangles | LOD1 triangles |
| --- | ---: | ---: |
| Oak | 5,387 | 2,218 |
| Birch | 6,545 | 2,683 |
| Scots pine | 8,089 | 3,303 |

Each species includes two GLBs in `models/`, with embedded bark and alpha-masked foliage textures, and separate reusable texture files in `textures/`. Material design limits each model to two primitives. Y-up with metre-scale coordinates and root origin at the soil. The manifest includes nominal size, triangle counts, exact file sizes, checksum and a provisional trunk collider hint. Collider hints are not implemented collisions. Numerical budgets and LOD distances are provisional and require profiling; this pack is not a validated dense-forest performance result.

## Source and reproducible preview

- Run `python tools/build_trees.py` at repo root with numpy and Pillow installed to regenerate meshes, textures and manifest.
- Run `python tools/build_tree_preview.py` to generate an offline single-file WebGL 2 asset viewer named `tree-studio.html`. It uses the actual GLB bytes and provides orbit, zoom, species and LOD controls. No external libraries or network calls.
- Source artwork is in `source/`; do not overwrite it when iterating.
- Verification: all six GLBs imported in Blender 4.3.2 with expected triangle counts, and all three near-detail models rendered together. Preview JavaScript passes Node syntax check. Browser runtime verification was blocked because the available Chromium executable could not launch. Mobile device profiling and an interactive forest benchmark remain open.
- Next: refine models against our approved concept, add variants only after visual review, then profile representative foliage density, GPU memory, alpha overdraw, batching and LOD transitions before the production asset budget is fixed.

## Original image generation briefs

tree_concept:

Use case: stylized-concept. Original game asset concept artwork sheet for It Takes a Village, a realistic-proportioned painterly stylized 3D browser game, same warm handcrafted art direction as a lush temperate fairytale woodland. Three distinct mature tree species isolated in a clear neutral light warm-grey studio scene, arranged in three columns with equal ground line: far left an enormous mature European oak with curved ridged wide trunk, spreading irregular broad branches and dense irregular lobed green canopy; center an elegant slender silver birch, pale bark with dark horizontal markings, thin asymmetric branches and airy lighter lime-green foliage; far right a mature Scots pine with copper dark scaly bark, tall crooked trunk and asymmetric tapering tiers of dark evergreen needles. Roots, ground contact, bark and leaf clusters visually legible. Strong natural proportions, warm sage/fern and cool pine greens, painterly surfaces, realistic but simplified 3D geometry. Each tree entire silhouette visible with generous margins and gaps, deliberately distinct profiles, original designs, concept art for repeatable game models, no writing, labels, text, logos, people, background vegetation or watermark. Landscape wide.

foliage_atlas:

Use case: stylized-concept. Asset type: production cutout texture atlas for an original painterly stylized realistic mobile 3D game. On genuine transparent background, a clean horizontal strip of exactly three fully isolated separate flat foliage sprigs, equally spaced and each occupying one third of canvas with generous transparent margins on all sides, no overlap: left, mature oak broad leaf spray with 15-25 overlapping lobed leaves of sage, olive and warm green seen face-on, leaves tightly grouped in naturally irregular oval silhouette; center, birch spray with many smaller pointed triangular leaves of fresh lime and pale fern green, subtle twig, airy irregular silhouette; right, layered rich green Scots pine needle bough seen face-on with broad tapered silhouette and discernible elongated needle sprays. Soft hand-painted texture and mild natural shade variations, no dramatic specular, no cast shadows, no ground, no backdrop, no text, no logos, no frame, true transparent pixels around and between clusters. These will be individually cropped and placed many times as alpha-tested foliage cards in a 3D game. Wide horizontal 3:1 style composition.
