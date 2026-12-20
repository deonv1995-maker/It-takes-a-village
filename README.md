# It Takes a Village

## Project status
Blank-slate preproduction. Art direction and the three master concept artworks are approved. The project owner selected mobile browser as the deployment target on 18 December 2026. No final renderer, camera perspective, world layout, or gameplay system has been committed yet.

## Art direction — approved 2026-12-18

**Stylised realism with a painterly, adventurous fairytale atmosphere.**

- **A / Stylised realism:** believable proportions, functional architecture, convincing scale, immersive environments, and grounded material behaviour.
- **B / Painterly realism:** deliberately simplified geometry and surface detail, expressive colour, atmospheric lighting, handcrafted textures, and a sense of discovery.
- The goal is a world that feels inhabited and believable without requiring photorealistic rendering or excessive asset complexity.
- Performance must be designed into visual production. Painterly styling is a creative choice, not a substitute for profiling.

### Proposed visual language
These are working proposals to validate through art tests, not additional locked decisions.

| Element | Direction |
| --- | --- |
| Architecture | Plausible structural forms, varied silhouettes, imperfect handcrafted surfaces; visible construction logic. |
| Terrain | Organic elevation, layered ground cover, believable material transitions and readable pathways. |
| Vegetation | Natural proportions, distinct silhouettes and species variation; layered foliage with distance-based simplification. |
| Materials | Earthy, tactile, hand-painted colour variation supported by restrained roughness and normal detail where beneficial. |
| Lighting and atmosphere | Warm and cool contrast, soft atmospheric depth, legible silhouettes, occasional fairytale-like moments of light and colour. |
| Characters and creatures | Believable anatomy, readable shapes and expressive animation; not exaggerated or cartoonish unless approved through tests. |
| Interface | Clear, unobtrusive and readable; visual design to be established alongside the camera and control scheme. |

### Asset production principles
- Establish an original, cohesive visual identity. Do not reproduce another game's distinctive artwork or assets.
- Develop a shared palette, material library, scale convention, naming scheme and asset validation rules before bulk production.
- Build modular, reusable environmental and architectural pieces, with deliberate variation rather than repetitive identical forms.
- Retain source assets and produce engine-ready versions separately.
- Test representative assets in context before expanding the asset library.
- Define measurable geometry, texture, shader, memory and draw-call budgets after target devices and rendering technology are chosen.
- Prefer reusable materials, instancing or batching where supported, level-of-detail strategies and sensible culling; verify performance with profiling rather than visual assumptions.
- Preserve clear boundaries between visual assets, gameplay definitions, simulation, input, UI, persistence and deployment.

## Production order
1. Visual exploration and original concept studies.
2. Choose camera, platform targets and technical rendering constraints before finalising the asset specifications.
3. Build an interactive art-direction benchmark and evaluate it for readability, immersion, visual cohesion and performance.
4. Approve the asset standards and produce modular asset families incrementally.
5. Define the world and core gameplay loop; develop gameplay systems around a stable, tested core.
6. Expand, polish, profile and verify playable builds.

## Milestone 01 — Visual benchmark
Create a representative scene with a small settlement, varied terrain, vegetation, water, material transitions and atmospheric lighting. Test the same representative assets under day/night or weather variations where applicable. Its purpose is to validate the art direction before bulk asset production.

No concept image or benchmark is considered a verified in-engine result until implemented and profiled on the chosen target.

## Visual development

[Master concept artwork — v1](art/concepts/README.md): original woodland, inhabited village and open river valley studies, including generation briefs. Approved by the project owner on 18 December 2026 as our shared visual reference; pending in-engine validation.

### Next proposed milestone — Visual Development Kit
Define the visual asset standard, select camera and deployment targets before specifying technical budgets, and produce a limited representative asset set covering trees, ground materials, rocks, foliage, a small architectural kit and props. Validate them together in a dedicated interactive benchmark before scaling production. Mobile browser is approved; renderer, camera and final numerical asset budgets remain open decisions.

### Tree Pack 01 — refined v2 models
[Original tree family](art/trees/README.md): oak, birch and Scots pine with two portable GLB detail levels each. The initial models, source texture artwork, deterministic mesh generator, browser preview source, manifest and rendered lineup are included. V2 adds original painted bark textures, edge-conditioned texture repeats, 16-bit mesh indices, more consistent LOD foliage distribution, recessed root tips, and rendered-image fallback views. A separate private mobile browser asset preview has been published; in-browser runtime and forest-scale performance remain unverified.

### Woodland Testing Ground — Alpha 01

[Benchmark notes and build instructions](docs/woodland-benchmark.md). A separately hosted, walkable visual test using the same V2 GLB tree assets, with density selection, terrain, touch controls, instanced rendering and diagnostic counters. Mocked loading/control tests passed; mobile browser GPU performance is pending device review.

### Vegetation Pack 01 — Woodland Alpha 02

[Vegetation asset collection](art/vegetation/README.md): nine original models, shared authoring utilities, habitat-weighted distribution, selectable cover density and rendered asset gallery. The Tree Pack V2 regenerated byte-identically after extraction of the shared exporter. The private hosted benchmark is updated; real mobile performance remains pending device review.

### Terrain Pack 01 — Woodland Alpha 03

[Terrain and stone asset collection](art/terrain/README.md): four original tiled ground surfaces, six low-poly opaque rock GLBs and rendered previews. Terrain blends soil, moss, worn trail and exposed stone; 420 deterministic rock placements avoid the trail and tree trunks. Added a ground-detail comparison toggle. Native GLES 3 shader compile/link, deterministic model generation, Blender imports, and mocked browser startup/input checks passed. The preview browser lacks WebGL 2, so actual mobile rendering and performance still require device review.

### Village Architecture Pack 01 — Village Alpha 04

[Modular architecture assets](art/architecture/README.md): six original surface textures, 17 reusable metre-scale parts and three recipe-assembled buildings. Separate walkable village benchmark uses the same renderer as Woodland Alpha 03, with a seven-instance layout, graded building footprints, actual door/window openings, wall collision hints, raised floor traversal, and an architecture gallery with native GLB downloads. Verified deterministic outputs, Blender imports, mock runtime for both routes and native GLES 3 shader link; real mobile GPU performance is undetermined.

## Settlement catalogue

[Building catalogue and agricultural land design](docs/settlement-catalogue.md): approved initial building list with a separate fishing hut and dock, plus proposed modular agricultural land parcels and an updated art production sequence. No farming gameplay has been implemented yet.


### Residential Pack — Village Alpha 05

Four residential silhouettes share the original architectural materials: the existing cottage, family longhouse with veranda, L-shaped farmhouse with accessible service wing, and two-storey manor. [Residential recipes and asset specifications](art/architecture/README.md). Six assembled buildings in the gallery; ten scene placements. Model imports, deterministic GLB generation, native shader linking and mocked collision/floor/loading tests passed. Architectural LODs, upper-storey navigation, final furnishings and real phone profiling remain open. Next: agricultural buildings and field/crop visuals.

### Agricultural Pack 01 — Farm Alpha 06

[Farm structures, crop catalogue and parcel art specification](art/agriculture/README.md): seven farm building models and eight modular field/crop cell models, including all six proposed wheat-field visual states plus mature cabbage and carrots. Separate farm route shows eight structures (including the existing farmhouse) and 72 field cells grouped into eight parcels, using the same renderer and controls. Forest Alpha 03 and Village Alpha 05 remain available. Verified model imports, previous asset hashes, mocked loading/clearance/entries/terrain positions and native shader compilation. This is visual preproduction only: no farming simulation, player placement, living animals, animated sails, distant crop/building LOD or mobile hardware measurements. Next: production and waterside asset families (including fishing hut and dock).

### Production & River Pack — Alpha 07

[Production and waterside architecture](art/architecture/README.md): eight function-specific workshop models plus a fishing dock; shared procedural iron, ceramic, linen and leather textures; visual workstations and semantic station anchors, no actual crafting or jobs. The standalone production benchmark adds an optional terrain-carved river with a single animated opaque water draw and traversable raised dock. The existing woodland, village and agricultural routes preserve their original models, layouts and startup asset counts. Model imports and hashes, all four mocked runtime checks and native shader link passed. Gallery includes inspection cutaways and a separate illustrative riverside model render. Actual mobile GPU behavior, distant architecture LOD, interactive props, swimming, fishing, NPCs and economy are pending. Next: commercial and community architecture.

### Civic and commercial pack — Village Alpha 08

Six distinctive commercial/community structures and a separate stone plaza: tavern, market court, trading post, bakehouse, meeting hall and bell chapel. [Civic assets and assembly recipes](art/architecture/README.md) document original models, visual station anchors and a separate level town-square benchmark using the existing shared renderer and well model. Mocked entry, floor, collision, placement and shortcut tests pass; native GPU and real phone performance remain open. Next: infrastructure pack.

### Infrastructure pack — Alpha 09

Nine original infrastructure models complete the initial building catalogue: resource depot, food store, timber bridge, three-arch bridge, watchtower, gatehouse, and three palisade modules. [Infrastructure specifications](art/architecture/README.md) document reusable connection metadata, walkable bridge profiles and an isolated riverside test. Same renderer and material library; mock traversal, collision, seam and regression tests validate the art benchmark. Watchtower upper deck, gate mechanisms and storage are not interactive yet. Next: standalone furnishings/props and construction-stage kits.

### Standalone furniture and interior pack — Alpha 10A

[Interior asset kit](art/props/README.md): fourteen independently reusable original GLBs, 6,256 triangles combined, using existing materials. Separate furnished-home benchmark uses the existing two residential models and 19 independent props. Parent floor/surface anchors, meaningful collision footprints and a rendered gallery support consistent assembly. Mocked traversal, clearances and attachment heights are validated; no dynamic lighting, inventory, placement gameplay or measured phone FPS. Next: exterior village decorations, equipment and construction-stage variants.

### Outdoor village details — Alpha 10B

[Outdoor village kit](art/outdoor/README.md): fifteen original independent GLBs (6,471 total unique triangles), including containers, carts, cloth, yard and street furniture. Existing cottage, trading post and woodcutter lodge form a separate decorated-yard benchmark with 26 new prop placements. Model imports, deterministic generation, mock traversal, ground contact, door/road clearance and all previous benchmark checks passed. All props remain static; real phone performance is not measured. Next: tools and workstation equipment (10C), then construction-stage art (10D).

### Tools, equipment and harvested materials — Alpha 10C

[Equipment and resource pack](art/equipment/README.md): thirty standalone GLBs, 8,465 total unique triangles, with twelve handheld grip/working-point anchors and four workstations. The isolated equipment yard uses two existing workshops, 7 workbenches, 3 other stations and 26 independent items (38 placements). Benches expose model-derived surface bounds and height for deterministic display packing. Actual GLB imports, deterministic builds and all benchmark regression tests pass; gear, resources and stations remain art only. No phone GPU measurements or gameplay-equipment architecture changes. Next: construction-stage variants (10D).

### Construction Stage Art — Alpha 10D

[Construction stage kit](art/construction/README.md): three base building families each demonstrate six stages (15 new GLBs plus the three original, unchanged completed models). Actual model renders, a touch-friendly stage inspector and three walkable construction yards. Geometry derives from existing recipes with stage-specific traversal metadata rather than duplicate buildings. This is art preproduction, not playable construction or NPC jobs.

### Wildlife Pack 01 — Alpha 11A

[Wildlife catalogue and model pipeline](art/wildlife/README.md): eight original metre-scale animal variants (seven species), two model LODs each, one shared opaque fur texture, and semantic authoring anchors. Mobile-friendly rendered gallery and a separate walkable meadow with fourteen posed animals. Static assets can now opt into distance-based LODs without changing existing single-model scenes. Not yet skinned, animated, interactive, or profiled on a physical phone.

### Livestock Pack 01 — Alpha 11B

[Farm animal catalogue and shared pipeline](art/livestock/README.md): eleven adult variants across seven domestic species, 22 static LOD models, and semantic wing/limb/head/tail authoring anchors. Image-only rendered gallery plus a walkable farm with 19 animals and six reused agriculture buildings. The existing wildlife GLBs and manifest regenerate byte-identically after separating shared export, render, gallery and model validation helpers. No animal AI, rigging or functional husbandry yet.

### Character Pack 01 — Alpha 11C

[Character and first-person arm catalogue](art/characters/README.md): 12 original villager presets and four independent hand/forearm poses (32 GLBs including both LODs). Shared anatomy, facial/wardrobe recipe definitions, semantic authoring anchors, and a grip origin compatible with existing equipment. Image-first gallery and a separate walkable character yard. Static stylized art only; rigging, actual runtime outfit customization, gameplay, and phone profiling remain pending.

### Animation Foundation — Alpha 11D.1

[Reusable rigging and motion study](art/animation/README.md): eight derived skinned GLBs covering both LODs of a villager, deer, cow and hen. Three anchor-driven rig families and twelve looping clip studies. Static assets and all existing walkable benchmarks remain unchanged. Separate animation gallery shows native model renders and offers both GLB downloads. Automated bind/weight/animation contracts and native GLB imports validate the foundation. Initial motions remain approximate and in-place; broader coverage, IK, first-person rigging, runtime animation and real mobile GPU tests remain pending.

### Animation and asset review — Alpha 11D.2

Expanded the animation studies to 10 model sets with 24 clips and both LODs. Added canonical grip attachment and mobile frame inspection. Updated the well's masonry and recessed basin and the hoe's transverse cutting blade. See [review backlog](docs/asset-review-backlog.md) for the remaining architecture, character/animal surface and equipment work.

### Architecture access — Alpha 11D.3

The manor has a 16-tread timber stair, real cutout, upper landing and guardrails. The shared benchmark resolves reachable elevated floor zones from the current foot height instead of automatically snapping to the highest surface. Tavern and market staff areas, the trading post and kitchen side entrances, and the council and chapel benches were corrected. The village location selector includes the manor entrance and staircase; the architecture gallery includes a cutaway. See docs/asset-review-backlog.md for remaining work.

### Civic clearance follow-up — Alpha 11D.3.1

The altar and council seating now have approximately 1.3 m of clear space behind them, accessible from either side. Town test shortcuts and regression checks cover both rear aisles.

### Character surface refinement — Alpha 11D.4a

First review subset: red deer stag, European rabbit, bull, rooster, village woman and blacksmith. Both LODs share a compact eight-surface atlas with cylindrical profile UVs and matched seam normals, finer coat/feather detail, skin and hair separation, woven cloth and leather, smoother major profiles and subtle garment folds. Existing animated source models and clips are intentionally unchanged while the new appearance is reviewed. The remaining presets adopt the surface system in a later pass.

### Continuous animal anatomy — Alpha 11D.4b

Stag, European rabbit, grey wolf, bull and sow use the opt-in anatomy stage. Authored anatomical volumes are voxel-unioned, softened and decimated in Blender, with continuous model-space surface mapping and coat markings. The exported body is one closed connected triangle mesh, and small features retain the original geometry and anchors. Blender must be on PATH to rebuild the selected variants. Static review assets only: animated sources, rigs and loops are unchanged.

### Sculpted human faces and open hands — Alpha 11D.4c

The village woman, farmer and blacksmith review presets use a shared parametric head surface with continuous eye-socket, cheek, nasal and jaw relief, fitted hairstyles, and local skin colour. The open left/right first-person hand and forearm skins use the existing closed-shell anatomy remesh stage, including fingers and thumb; cuffs and nails retain their own surfaces. The release preserves the existing 13k NPC / 5k arm triangle limits and lower LODs. Grip poses and the source NPCs used by the existing animation pack are intentionally unchanged pending a separate deformation-aware migration.

### Tailored silhouettes and continuous NPC joints — Alpha 11D.4d

The three reviewed NPCs now share one named topology profile (`tailored-v1`), with shaped torsos, fused shirt and sleeves, separate continuous skin shells for each hand/forearm and separate closed boot shells. Dress pleats follow the garment silhouette and belts/cuffs retain independent materials. The region-aware anatomy stage preserves the single-GLB material contract, semantic anchors and LOD budgets. The currently animated source models are not modified; this is static inspection art and not a rig migration.

### Character anatomy pilot — Alpha 11E.1 (review only)

[Two-character pilot](art/character-pilot/README.md) uses CC0 anatomical source meshes and original wardrobe studies, with four static GLBs, two LODs per character and actual rendered angles. The existing character yard and animation pack are unchanged. Garment fit, hair, rigging, deformation and phone testing remain open; do not promote the pilot to the stable NPC catalogue yet.

### Alpha 11E.1a — character garment correction

Corrected the collar ring and male tunic geometry reported in the mobile preview. The robe now extends from its fitted torso boundary with outward winding, without relying on cloth physics. Stable catalogue and rig assets remain unchanged.

### Alpha 11E.2 — female master review

The female pilot has a continuous fitted wool dress, surface-fitted apron and belt; the approved male mesh and renders remain byte-identical. Both female LODs retain shared conventions. First-person arm/hand parity is documented explicitly in [character art direction](docs/character-art-direction.md). No runtime promotion or rig changes.

### Alpha 11E.2a — hair LOD review fix

Protected the female crown topology from decimation after reproducing LOD1 scalp holes in native GLB renders. Both LODs now have matching crown coverage at the reported angle. Added actual low-detail fallback and crown comparison views; stable models and the approved male remain unchanged.

### Alpha 11E.3 — character motion review
Independent skinned male/female pilot GLBs at both LODs reuse the existing humanoid contract and idle/walk clips. See [character motion pilot](art/character-pilot-rig/README.md) for build/test commands and known clearance, foot planting and first-person limitations. Approved static masters and stable gameplay assets remain unchanged.

### Alpha 11E.3a — gait and garment refinement
The isolated character motion pilot now solves stance/swing ankle targets and uses garment-specific binding and a walk-only apron clearance shape. Ground-contact regression checks and side-angle native renders cover both LODs; static character masters and stable animation models remain unchanged.

### Alpha 11E.4 — first-person hand review
Four anatomical left/right male/female arms share the approved character skin and wardrobe source. Independent 18-joint finger rigs and canonical axe/torch attachment examples are available in the [first-person hand pilot](art/character-pilot-hands/README.md). Existing stable world-character and equipment packs remain unchanged.

### Alpha 11E.5 — equipment contact and two-hand carry
The [contact-aware grip pilot](art/character-pilot-grips/README.md) measures the existing timber handle geometry to solve individual finger poses. Three single-hand examples and both male/female two-hand shovel assemblies retain their original assets; the two-hand assembly shares one equipment mesh and a common carry root. This is an isolated asset review, not a gameplay integration or complete collision/IK system.

### Alpha 11E.5a — ergonomic first-person correction
The revised [first-person grip review](art/character-pilot-grips/README.md) adds camera-space mounts, handed tool attachment, palm-aligned finger wrap targets and measured polygonal shaft clearance. The same original character and equipment geometry are retained; the review is pending owner acceptance before tool-use animation.
