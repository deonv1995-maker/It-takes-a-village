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

## Owner-approved master and first-person parity — Alpha 11E

The owner approved the corrected male pilot after 11E.1a. Treat this as the visual baseline, not as a deformation-ready runtime asset. Preserve its reviewed mesh/material output when iterating on other presets. The female pilot uses the same anatomy/atlas/scale pipeline; keep each body and garment separable in authoring while deriving portable review meshes from the same definitions.

Roadmap: 11E.2 female master review; 11E.3 age, stature, build and face variation; 11E.4 occupation wardrobe; 11E.5 first-person arms/hands; 11E.6 compatible shared rigging and animations; 11E.7 equipment interactions and deformation tests. These are review gates, not claims of completed gameplay. Do not promote unreviewed assets into the stable catalogue.

First-person requirements are part of the character art standard, not a separate art style:
- Author arm/hand skin geometry from the same licensed anatomical source and character proportions, with realistic wrist continuity, fingers, nail shape, knuckles and skin tones; use the same material/skin palette and wardrobe IDs. Forearm sleeves/gauntlets follow the selected outfit and equipment.
- Use a separate viewmodel rig/camera-space rendering where needed for perspective, with a documented mapping to the shared character and equipment attachment semantics. Keep world-space interaction, equipment state, durability and damage in the existing shared game systems; animation must not own those systems. Do not introduce a competing inventory or tool state.
- Support left/right open-hand and gripping poses, grip variants for existing tool handles and equipment anchors, torches in the off hand, two-handed tools, bows and shields. Respect existing canonical grip definitions; use IK/pose blending where appropriate rather than duplicate tool-specific world logic.
- Validate close-up first-person appearance, wrist and sleeve continuity, thumb/finger joint deformation, grip alignment, no tool/object clipping, readable action silhouettes, camera clipping, and mobile performance. Review empty-hand, carrying, chopping, digging, building, harvesting, hunting and combat poses before release. No cloth/rigging simulation is assumed to fix bad static fit.

### Alpha 11E.3 — revised order: rig before population expansion

After the owner accepted the female hair correction, prioritize a shared humanoid rig and motion review before expanding character variation. The 17-joint idle/walk pilot derives from the approved static assets at both LODs, isolated from stable NPC assets. Use the existing animation contract rather than a competing skeleton/controller. The next gates are deformation and garment clearance, then first-person anatomy/rig and grip parity, then expanded movements and population variants. Fingers are rigid in this first stage; cloth physics, foot planting, and physical phone profiling are not claimed.

### Alpha 11E.3a — walk deformation review

Use the shared humanoid joints but solve ankle paths from anatomy and stance/swing phases for the pilot; the existing stable animation pack is unchanged. Cloth-boundary weights and apron-underlayer binding are separate from the controller. A bounded walk-only apron clearance target leaves the original neutral geometry unchanged. Preserve the shared clip names and inspect both LODs from front/side; runtime terrain IK and movement-speed matching, detailed hand articulation, first-person parity and larger actions remain separate gates.

### Alpha 11E.4 — anatomical first-person foundation

Extract first-person hands and sleeves directly from the accepted body/wardrobe authoring pipeline rather than creating a second visual style. The viewmodel retains the existing canonical equipment grip socket and adds individual anatomical finger joints, independent of the 17-joint world-character rig. Use separate camera-space assets with no gameplay ownership. The isolated 4-hand/2-equipment review pack verifies embedded atlas parity and attachment contracts; detailed contact, two-handed tools, animation actions, hand combinations and mobile runtime acceptance remain outstanding.

### Alpha 11E.5 — shaft-relative contact studies

Keep equipment source geometry and approved arm geometry immutable. Solve finger contact using measured canonical shaft sections and deformed skin vertices, not one universal curl. Two-handed review assemblies use a single equipment mesh, separate hand rigs and a shared carry transform; future runtime tool actions must preserve shaft-relative attachment and handle transitions independently of gameplay ownership. The sampled contact tolerances are an art-review gate, not physical collision guarantees. Runtime reach, tool actions, elbow IK, mobile profiling and owner visual approval remain pending.

### Alpha 11E.5a — camera-space carry validation
The horizontal 11E.5 pose was not accepted by the owner. Use a separate camera-space mount (camera at origin, looking down -Z with +Y up); the tool's working end must face an ergonomic carry direction and the thumb orientation must be side-specific. Validate the palm wrap and two-handed tool attachment with actual exported GLB renders from the first-person camera and separate full-tool/contact views. Contacts use sampled convex shaft sections rather than a circumscribed circular proxy. Do not treat static poses as completed runtime IK or action animation.
