# Settlement building catalogue and agricultural land

## Approved scope — 19 December 2026

Project owner's starting building list is approved, including one additional fishing hut. This is a production catalogue, not a promise that all structures are available immediately in gameplay. All building shapes will be original; assign each a recognizable silhouette and visual purpose before bulk modeling.

| Category | Catalogue |
|---|---|
| Residential | Small cottage, family house, large farmhouse, manor house |
| Production | Woodcutter's lodge, hunter's lodge, blacksmith, carpenter's workshop, sewing workshop, herbalist hut, pottery workshop, **fishing hut** |
| Agriculture | Barn, windmill, chicken coop, pigsty, cowshed, stable, sheepfold |
| Commercial and community | Tavern, marketplace, trading post, bakery, village hall, chapel |
| Infrastructure | Resource storage, food storage, well, bridges, watchtower, gatehouse, fishing dock, palisade walls |

The fishing hut is a distinct riverside production building (work area, equipment and sheltered storage); the dock is a waterside access structure. No fishing gameplay is implemented yet.

The residential family now has four original assets (Village Alpha 05): Hearthside cottage, family longhouse, L-shaped farmhouse, and two-storey manor. These are art-benchmark models, not final building definitions. The prototype carpenter workshop and generic storehouse remain art tests; Alpha 07 adds a fuller carpenter workshop without overwriting the original prototype. The well, fence and gate already have art prototypes.

## Agricultural land — proposed design for review

Fields and plots are separate placeable land parcels rather than ordinary building meshes. Players should be able to lay out and expand farms adjacent to barns, farmhouses, wells, livestock and storage. Plan crop rows, furrows, edge blending, paths, fences and multiple visible growth states before creating final assets.

Proposed parcel classes:

- Broadacre fields: e.g. wheat, barley, rye, oats, flax.
- Vegetable plots: e.g. cabbage, carrots, onions, beetroot.
- Orchards: e.g. apples, pears, plums, cherries.
- Pastures: livestock grazing and enclosure space.

Proposed technical boundary: a farm parcel definition records its footprint/transform and tiling cells; the field visual layer consumes parcel/cell state, rather than modeling individual terrain patches as buildings. Crop definitions and season/growth rules live separately from field visualization and job assignment. Use shared resource/storage, construction and NPC-work contracts once implemented. Keep parcel geometry aligned to natural terrain and use texture/material masks plus instanced vegetation, avoiding one draw call or simulation object per plant. The main field visual states to demonstrate are untilled, tilled, seeded, growing, ripe and harvested. Numerical cell dimensions, field sizing limits, crop selection, soil fertility, growth, tools, seasons, NPC jobs and yield balancing are not yet approved or committed to gameplay.

## Production sequence and progress

1. Residential art models completed in Alpha 05. Agricultural structures completed as art models in Alpha 06 (barn, windmill, chicken coop, pigsty, cowshed, stable and sheepfold).
2. Initial field visual kit completed in Alpha 06: six wheat states plus mature cabbage and carrot rows. Eight demo parcels use expandable 2m cells in a separate farm benchmark; player-driven placement and mechanics are pending. Orchard and dedicated pasture visual kits, additional crop stages and varieties remain open.
3. Production and waterside art models completed in Alpha 07: woodcutter, hunter, forge, carpenter, sewing, herbalist, pottery, fishing hut and dock. Working-prop visuals and data-driven station anchors are included. Commercial/community art models and the town square completed in Alpha 08: tavern, marketplace, trading post, bakery, village hall, chapel and a separate paved plaza. The plaza is a placeable ground asset, not a building. Infrastructure art completed in Alpha 09: dedicated resource and food stores, timber and stone bridges, watchtower, gatehouse, and three palisade modules (straight, corner, termination). Existing well and dock complete the initial catalogue. Reserve final layout for world design.
4. Standalone interior kit completed as art models in Alpha 10A: fourteen furniture, cooking, light and textile assets with two furnished-home test layouts. Exterior village decoration kit completed in Alpha 10B: fifteen independent art models for storage, transport, farmyards and street details, with three decorated building yards. Tools, workshop equipment and harvested materials completed as 30 independent art models in Alpha 10C, including 12 handheld grip/working-point anchors and 4 workstation types. Construction-stage art completed in Alpha 10D for the original cottage, open-front workshop and generic storehouse: six states per family, generated from their existing recipes. Other building families still need stage adapters.
5. Living world assets: Alpha 11A adds seven woodland species and eight variants as static art models with two LODs and authoring anchors. Alpha 11B adds seven domestic species and eleven adult variants as static two-LOD models linked to the existing coop, pigsty, cowshed, sheepfold and stable. Villager and first-person arm art completed in Alpha 11C. Initial representative rigging and motion studies completed in Alpha 11D.1; complete rig coverage and runtime animation remain open. Wildlife species/habitat tags and livestock housing references are separated from behavior, breeding, capacities, yields and population rules.
6. Review remaining asset coverage, design the fixed world layout, then design and test the shared economy, farming and construction loops as a small playable vertical slice. Keep art validation separate from gameplay architecture.

No final renderer, mechanics, map layout or gameplay architecture is changed by this document.

### Character art — Alpha 11C

The initial villager wardrobe catalogue now includes residents, farmer, woodcutter, blacksmith, fisher, merchant, herbalist, seamstress, elders and a child. These are static presets from the shared [character recipes](../art/characters/README.md), not assigned jobs. Separate left/right first-person open and grip meshes follow the equipment coordinate convention. The next step is a shared skeleton and animation pipeline before player/NPC simulation.

### Animation foundation — Alpha 11D.1

An initial [shared rig and clip study](../art/animation/README.md) covers one humanoid, two quadrupeds and one bird, with identical joint layouts between their near and far detail levels. The static art remains canonical. Expand and refine rig coverage, first-person hands, clothing deformation, gaits and interaction motion before integrating any animation controller or autonomous behavior. No gameplay architecture is changed.
