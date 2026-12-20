# Asset review and correction sequence (20 December 2026)

Feedback from the project owner's review of the private Asset Studio.

| Priority | Issue | Acceptance checks | State |
|---|---|---|---|
| 1 | Well overlapping stones and visible ground beneath | Non-intersecting wedge masonry; closed basin; recessed water with surface detail | Geometry and static water texture updated in 11D.2 |
| 1 | Hoe head resembles an axe | Transverse draw-hoe blade perpendicular to handle; working anchor at cutting edge | Geometry updated in 11D.2 |
| 2 | Upper floor inaccessible | Actual stairs, opening, railings, headroom, collision and traversal tests; future NPC navigation uses same walkable geometry | 16-step manor stair, deck opening, level-aware floors and guards in 11D.3; player traversal tested; NPC navigation not integrated |
| 2 | Furniture in doors, tight space behind counters and reversed benches | Verify full-size player paths and entrance clearances, orient seating toward intended surface; use shared placement/collision data | 11D.3 tavern, trading post, marketplace, meeting hall and chapel corrected; tested specific entrance and work routes |
| 3 | Livestock, wildlife and villagers resemble smooth joined shapes | Believable anatomy, continuous silhouettes, localized fur/feather/skin/cloth texture detail; preserve rig, grip and LOD contracts and check deformation | 11D.4a six representative static models, paired LODs and surface atlas; other presets and animated-source migration pending |
| 4 | Hunting equipment | Separate hunting catalogue for spear, bow, arrows, quiver, traps and harvested goods | Pending |
| 5 | Armour and battle equipment | Separate equipment catalogue for armour, sword, shield, clubs and long spear; consistent wearable/handheld anchors | Pending |

Keep these corrections incremental and preserve the approved painterly stylized realism. Asset previews are inspection scenes. They do not establish final game mechanics. Well water is opaque and static in this revision; animated ripples and reflection are future rendering work.

11D.3 introduces opt-in elevated floor zones and vertical collider ranges. The stair uses a smooth collision ramp under actual treads, with grounded walking on the lower level unless a connected ramp is reached. The building recipe owns the opening dimensions. This does not introduce general-purpose physics or NPC pathfinding.

11D.3.1 follow-up: the chapel altar and council table/seats were moved forward; enlarged raised platforms maintain an approximately 1.3 m physical rear aisle. Both approach routes, rear-aisle width and actual floor heights are covered by town traversal regression checks. Review shortcuts lead behind each furniture group.

11D.4b: the stag, rabbit, grey wolf, bull and sow use a single closed remeshed body across torso, neck, head and limbs (tail where suitable). Small features remain separate; the static detail and LOD budgets are checked. The remaining animals and villagers, and migration to deformation-ready animation topology, remain pending. Blender is now required for these opt-in anatomy builds.

11D.4c: static face sculpt and fitted hair for village woman, farmer woman and blacksmith; connected first-person left/right open hand and forearm skin. Facial proportions remain stylized and clothing still uses modular garment geometry. Existing grip poses and animation source models are unchanged; rigged retopology and deformation checks remain pending.

11D.4d: three representative NPC bodies use shaped garments and independent closed shirt, arm and boot regions. Reusable named LOD settings and region tests check component topology, atlas isolation and semantic anchor bounds. Static review only; additional NPC presets and deformation-ready animation work remain pending.

Owner's reference images after 11D.4d revise the visual acceptance bar: see [character art direction](character-art-direction.md). Broad NPC rollout is paused in favor of a two-character quality pilot; the existing static and animated assets remain the stable fallback.
