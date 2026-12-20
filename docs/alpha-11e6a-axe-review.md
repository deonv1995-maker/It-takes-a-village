# Alpha 11E.6a — isolated axe action review

The approved 11E.5a carry pack is immutable input. `tools/build_pilot_axe_action.py` derives a separate candidate, preserving the source mesh, equipment geometry, skin and camera mount. It refines only the index finger pose against the actual shaft geometry; the carry and chop clips use the same corrected grip. The exported sample times are deduplicated after conversion to glTF float32.

Build locally with `python tools/build_pilot_axe_action.py` (NumPy and SciPy). The Pilot axe review Actions workflow builds and structurally validates the candidate and uploads it as an artifact. No changes to harvesting, inventory, durability, or the playable game are made by this exporter.

Review results: source axe index finger penetration approximately 4.46 mm; candidate approximately 2.50 mm, within the existing 3.5 mm strict digit gate. All five digits pass that gate and the 9 mm contact gate. Native Blender 4.3 imported and rendered ready, wind-up, impact, recovery and return; the revised impact pose lowers the arm so its open end is outside the review image. This is a sampled pose review, not continuous in-game testing.

The clip remains a one-shot candidate using shared-root motion; its manifest carries the duration and impact timestamp for later gameplay integration. Full arm IK, engine playback and mobile runtime testing remain outstanding. Do not promote to the playable game until those are validated; keep gameplay authority separate from animation.
