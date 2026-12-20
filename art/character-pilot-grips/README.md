# Alpha 11E.5 — contact-aware equipment and two-hand grip review

Five original viewmodels use the approved 11E.4 arm meshes and canonical equipment assets unchanged. Three single-hand studies (axe, hammer and torch) use individually solved finger poses; male and female two-hand shovel studies attach both independent 18-joint arm rigs to the same shaft. A common carry root maintains the relative positions without a second equipment mesh.

The solver measures the actual timber shaft cross sections, uses skinned digit surface points to balance contact and penetration, and constrains anatomically reasonable curl and thumb opposition. Contact checks are approximate (circumscribed shaft sections and sampled skin vertices), not a physics collision solver. The regression gate permits up to 3.5 mm local surface penetration and 9 mm median near-contact clearance. These isolated carry reviews do not establish gameplay reach, full wrist IK, grip transitions, tool swing or mobile performance.

## Review

| Study | Overview | Detail |
| --- | --- | --- |
| Male stone axe | ![Axe](previews/man-axe-overview.jpg) | ![Finger contact](previews/man-axe-0-contact.jpg) |
| Male hammer | ![Hammer](previews/man-hammer-overview.jpg) | ![Finger contact](previews/man-hammer-0-contact.jpg) |
| Female torch | ![Torch](previews/woman-torch-overview.jpg) | ![Finger contact](previews/woman-torch-0-contact.jpg) |
| Male shovel | ![Two hands](previews/man-shovel-overview.jpg) | [Primary](previews/man-shovel-0-contact.jpg) · [Support](previews/man-shovel-1-contact.jpg) |
| Female shovel | ![Two hands](previews/woman-shovel-overview.jpg) | [Primary](previews/woman-shovel-0-contact.jpg) · [Support](previews/woman-shovel-1-contact.jpg) |

The source-model downloads are in [models](models/). Overview cameras intentionally crop the upper-arm boundary and may crop long tools.

## Rebuild and verify

From the repository root with NumPy, SciPy, and Blender installed:

- `python tools/build_pilot_grips.py`
- `python tools/test_pilot_grips.py`
- `blender -b -t 4 --python-exit-code 1 -P tools/render_pilot_grips.py`

The automated checks independently skin the exported models at frame zero, measure contact against the canonical shaft, verify the original vertex data and equipment mesh, check animation loops, and assert exactly one tool per viewmodel. The stable world characters and Alpha 11E.4 hand pack are unchanged.
