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

The residential family now has four original assets (Village Alpha 05): Hearthside cottage, family longhouse, L-shaped farmhouse, and two-storey manor. These are art-benchmark models, not final building definitions. The prototype workshop and generic storehouse remain art tests. The well, fence and gate already have art prototypes.

## Agricultural land — proposed design for review

Fields and plots are separate placeable land parcels rather than ordinary building meshes. Players should be able to lay out and expand farms adjacent to barns, farmhouses, wells, livestock and storage. Plan crop rows, furrows, edge blending, paths, fences and multiple visible growth states before creating final assets.

Proposed parcel classes:

- Broadacre fields: e.g. wheat, barley, rye, oats, flax.
- Vegetable plots: e.g. cabbage, carrots, onions, beetroot.
- Orchards: e.g. apples, pears, plums, cherries.
- Pastures: livestock grazing and enclosure space.

Proposed technical boundary: a farm parcel definition records its footprint/transform and tiling cells; the field visual layer consumes parcel/cell state, rather than modeling individual terrain patches as buildings. Crop definitions and season/growth rules live separately from field visualization and job assignment. Use shared resource/storage, construction and NPC-work contracts once implemented. Keep parcel geometry aligned to natural terrain and use texture/material masks plus instanced vegetation, avoiding one draw call or simulation object per plant. The main field visual states to demonstrate are untilled, tilled, seeded, growing, ripe and harvested. Numerical cell dimensions, field sizing limits, crop selection, soil fertility, growth, tools, seasons, NPC jobs and yield balancing are not yet approved or committed to gameplay.

## Production sequence and progress

1. Residential art models completed in Alpha 05. Next: make farm infrastructure (barn, windmill, animal shelters) using the same reusable timber/stone/roof material system.
2. Establish the agricultural land visual kit alongside farm architecture: tilled furrows, early and mature crop models, vegetable rows, orchard and pasture boundaries. Test the first wheat field in the village art benchmark.
3. Expand production, waterside (fishing hut/dock), commercial and community architecture; reserve final layout for world design.
4. Add furnishings, props and construction-stage variants matched to each building's function.
5. Design and test the actual economy, farming and construction loops. Keep art validation separate from gameplay architecture.

No final renderer, mechanics, map layout or gameplay architecture is changed by this document.
