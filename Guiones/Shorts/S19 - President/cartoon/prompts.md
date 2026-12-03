# Current production artwork: pass four

The active artwork is in `v4/scene_*.png`, with a distinct integrated composition for each of the twelve scenes. Exact new prompts and source provenance are in `prompts_pass4.json`.

Three new full scenes were generated with the built-in `image_gen.imagegen` tool: a president leaning over the hook desk, a properly grounded president waving from the aircraft stair landing, and a seated desk close-up for the ending. The other scene-specific paintings were restored from pass two. The refueling painting remains unchanged.

`in_scene_motion_v4.py` applies small feathered movements to native pixels inside each scene's own head/torso regions. It keeps the original silhouette, lighting, clothing perspective, contact shadows, seated pose, rail grip and feet. It deliberately avoids replacement faces, floating joints and whole-body slides. The hook's foreground reaching arm is extracted from its own leaning painting and composited in front of the opening lid.

`case19_v4.py` retains the closed case, lid, interior and clear-cover assets from pass three. The case starts on the desktop with a contact shadow; the red button remains a fictional visual prop and is not pressed.

The old full-body puppet and its part assets are retained for history, but are not loaded by the active renderer. Prior production files are preserved in `_pass3_backup/`, `_pass2_backup/` and `_pass1_backup/`.
