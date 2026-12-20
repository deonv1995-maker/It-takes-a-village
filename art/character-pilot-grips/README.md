# Alpha 11E.5a — ergonomic first-person equipment review

This replaces the horizontal, palm-up placeholder poses from 11E.5. The exported GLBs now include a dedicated, camera-space carry mount: the equipment head points toward its working end, fingers follow the handle across the palm, and the right and left thumb face the correct end. The two-handed shovel uses one tool and independent character-matching arm rigs.

The first image for each tool is rendered from a fixed first-person camera; the whole-tool and grip images are separate inspection angles. These are **actual GLB renders**, not illustrative concept images.

## Male stone axe

![First-person axe](previews/man-axe-overview.jpg)

[Whole tool](previews/man-axe-whole.jpg) · [Grip detail](previews/man-axe-0-contact.jpg) · [Model](models/man-axe-lod0.glb)

## Male hammer

![First-person hammer](previews/man-hammer-overview.jpg)

[Whole tool](previews/man-hammer-whole.jpg) · [Grip detail](previews/man-hammer-0-contact.jpg) · [Model](models/man-hammer-lod0.glb)

## Female torch — left hand

![First-person torch](previews/woman-torch-overview.jpg)

[Whole tool](previews/woman-torch-whole.jpg) · [Grip detail](previews/woman-torch-0-contact.jpg) · [Model](models/woman-torch-lod0.glb)

## Male shovel — two hands

![First-person shovel](previews/man-shovel-overview.jpg)

[Whole tool](previews/man-shovel-whole.jpg) · [Primary grip](previews/man-shovel-0-contact.jpg) · [Support grip](previews/man-shovel-1-contact.jpg) · [Model](models/man-shovel-lod0.glb)

## Female shovel — two hands

![First-person shovel](previews/woman-shovel-overview.jpg)

[Whole tool](previews/woman-shovel-whole.jpg) · [Primary grip](previews/woman-shovel-0-contact.jpg) · [Support grip](previews/woman-shovel-1-contact.jpg) · [Model](models/woman-shovel-lod0.glb)

## Rebuild and verify

From the repository root with NumPy, SciPy and Blender installed:

- `python tools/build_pilot_grips.py`
- `python tools/test_pilot_grips.py`
- `blender -b -t 4 --python-exit-code 1 -P tools/render_pilot_grips.py`

Grips use a measured shaft profile sampled along the timber and around the angular cross section, constrained anatomical finger articulation and a grip direction specific to hand side. Automated tests verify source geometry, exported skin contact, tool heading and one-tool two-hand alignment. **Review status:** Structural and preview-level tests pass; two right index-finger samples (male axe and male shovel) still exceed the original strict 3.5 mm contact tolerance at approximately 4.5 mm. Run `python tools/test_pilot_grips.py --strict-contact` to enforce that unresolved production gate. The contact metric is sampled radial clearance against convex sections, not a complete mesh collision or IK system. Tool action animations, full elbow IK, and mobile runtime integration remain outstanding. The original world character and equipment meshes are unchanged.
