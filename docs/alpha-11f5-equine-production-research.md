# Alpha 11F.5 planning — equine asset production research

## Art gate and decision

The 11F.2–11F.4 horse review meshes are experiments, not accepted production animal assets. The user has rejected their appearance even beside the current NPC. The recurring defect is anatomical and surface fidelity, not simply the number of polygons. Do not keep modifying the same elliptical-loft silhouette and expect additional noise, subdivision, or a darker material to solve it. Keep all current playable routes intact.

### Evidence from published game art and development

- **Red Dead Redemption:** Rockstar art director Josh Bass described using a real Mustang for anatomy/proportion, altering structure and coat for different horses, and applying animated normal maps for muscular areas. Rockstar's own newswire links to the interview. [Rockstar newswire](https://www.rockstargames.com/newswire/article/o349k552o897ko/all-the-pretty-horses-the-technology-behind-red-dead-redemptions.html), [interview excerpts](https://www.ireddead.com/rdr/news/the-tech-behind-the-horses-from-gamespot).
- **The Last of Us Part II:** artist Priya Johal describes an original horse sculpt built over anatomical musculature by Frank Tzeng. Individual horses have adjusted anatomy, hand-finished textures, hair cards, tack, and shaders. [Joel's horse](https://priyajohal.artstation.com/projects/d8OE9x), [Ellie's horse](https://priyajohal.artstation.com/projects/WK2yYJ). These are workflow references, not asset sources.
- **Oasis Horse, Adarsh Shetty:** a detailed public game-asset case study, covering skeletal/muscular reference, high-poly sculpt, eyes and nostrils, hair cards, guided retopology, UV unwrap, and baked surface detail. It reports 9,396 polygons in the low-poly horse mesh (polygons, not triangles). [Complete breakdown](https://gamesartist.co.uk/oasis-horse/).
- **Equestrian the Game:** an Android reference with realistic breed-specific horses and customisation. Artist Marcus Rain Skoog documents a new breed he worked on, the Andalusian. No exact production triangle count is published in these sources. [Android game](https://play.google.com/store/apps/details?id=com.kavalrigames.etg), [artist portfolio](https://artskoog.artstation.com/projects/x3z5v4?album_id=14377188).
- **Red Dead Redemption II:** the GDC developer talk explains the later locomotion system; use its principles for animation rather than attempting to reproduce the game. [GDC presentation](https://www.youtube.com/watch?v=8vtCqfFAjKQ).
- **Mobile game-asset feasibility:** an independently published 7.7k-triangle rigged horse has 2K textures and permits reuse with credit; useful as an external comparison target, not a selected production mesh. [Model and stated license](https://sketchfab.com/3d-models/free-to-use-low-poly-horse-527c570af430404ba8458d473db8cc20). Verify provenance and license before considering any external asset; do not import proprietary game models, extracted models or commercial packs without permission.

## Proposed 11F.5 sculpt workflow

1. Choose a real-world working horse type (medium-sized multipurpose farm horse, not a racing breed); collect front, side, rear, three-quarter and face reference. Establish scale, skeleton and correct joint positions. Collect freely licensed anatomical references; reference real anatomy, not a specific commercial game model.
2. Separate a high-resolution anatomical master from all game mesh exports. Build the silhouette and large muscle groups first, then define head, jaw, facial planes, hock/fetlock, hooves, ears and nostrils; judge untextured front, side, rear and 3/4 renders alongside the existing woodcutter. Explicitly verify left/right symmetry, weight-bearing stance, leg lengths, neck-to-chest transition, shoulder blade, withers, hips, ribcage and jaw.
3. Retopologize around the head openings and working joints with directed edge loops for deformation rather than relying on indiscriminate triangulation of the fused surface. Preserve source sculpt and retopology separately.
4. Unwrap UVs; bake surface normal and occlusion from the sculpt, paint directional coat detail, regional pigment, keratin hooves, skin around eyes/nostrils, and roughness. Use restrained alpha-tested or opaque tapered mane/tail cards as compatible with the renderer. Do not add broad procedural grain.
5. Export near/far LODs, maintaining anatomical landmarks, silhouette, materials and anchor offsets. Use the current NPC as quality control, test the current renderer's support for texture channels before implementing a new material path, and avoid disrupting existing art. Candidate mobile budget is 8–12k triangles near and 2–4k far, subject to real mobile stress-test measurements; not a promised game requirement.
6. Only after visual sign-off, rig the production topology, validate joints/weight painting, then introduce walking/trotting/galloping, foot placement, and behaviors against a separate test harness. Reuse principles and pipeline across livestock and wildlife, not one universal animal shape or identical rig.

## Status

Research and proposed workflow only; no visual asset was changed by this document. The existing 11F.4 review remains accessible. Do not label the horse finished, ready for production, or performant until the review gates have actually been passed.
