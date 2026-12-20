# Character art direction — approved visual reference, 20 December 2026

The owner supplied medieval villager reference sheets after Alpha 11D.4d. The desired style is **grounded, painterly stylized realism**, closer to professionally sculpted, textured game characters than procedural mannequins. The reference is a visual-quality and wardrobe guide, not an asset to copy or extract. New designs must be original.

## Visual acceptance targets

- Human proportions and posture: believable heads, necks, shoulder slopes, ribcages, pelvises, knees, elbows, wrists and relaxed hands. An individual silhouette must communicate age, build and occupation. Avoid primitive lobes, spherical joints and exaggerated shoulder caps.
- Faces: clearly sculpted eye sockets, eyelids, ears, cheekbones, nose, jaw and lips; restrained expressions, skin variation and age cues. Hair should read as grouped sculpted locks with painterly strand detail, not a smooth helmet.
- Clothing: fitted or loose where appropriate; fabric folds motivated by gravity, belt tension and joints. Linen, wool and leather must have distinct matte finishes, seams, cuffs and hems. Wrinkled trousers, properly fitted footwear, shawls, vests, aprons, headscarves and layered tunics rather than uninterrupted cylinders.
- Color and wear: muted earthy colors with restrained accent colors, subtle wear on elbows, knees, hems and boots. Avoid shiny plastic, visibly repeating grid texture and uniform skin tone.
- Population: adult and elder women and men, children, stature/build variation, occupations recognizable by clothing and accessories. Role-appropriate relaxed/work poses are desirable but must come from animation, not a permanently posed mesh.

## Proposed production gate

Do not expand the current mannequin-like procedural geometry blindly across the rest of the population. Retain Alpha 11D.4d as a stable fallback. Start with two original representative adult characters (one man and one woman) with sculpted, textured, deformation-ready anatomy and layered clothing. Compare actual neutral-pose 3D renders — front, three-quarter, side and face close-up — against the agreed quality criteria. Do not mistake concept images for playable assets.

A source sculpt or suitably licensed original base mesh can be retopologized and baked to game meshes. A new or generated mesh requires provenance, cleanup, UV/material checks and deformation testing before integration. The art authoring approach may change; keep the public asset/rig contracts (metres, +Y up, +Z forward, grounded, semantic bone/attachment anchors and two LODs). Preserve shared character/AI/job systems. Reuse the existing mobile triangle and material budgets as initial targets and test on a physical mobile device before claiming performance. Do not replace rigged assets or stable game assets until a reviewed pilot meets visual and technical acceptance criteria.

Once the pilot quality is accepted, expand the wardrobe, age/body variations and NPC animation coverage using shared reusable assets.
