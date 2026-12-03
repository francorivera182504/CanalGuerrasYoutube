# Third-pass image generation

Current exact prompts and original generated paths are in `prompts_pass3.json`. All 21 jobs used the built-in `image_gen.imagegen` tool.

## Active cut-out layers

`pres_body.png`, `pres_head_closed.png`, `pres_head_talk.png`, `pres_head_blink.png`, `pres_arm_point.png`, `pres_arm_rest.png`, `pres_arm_salute.png`, `pres_arm_phone.png`.

All parts were generated on pure-white requested mattes in the established warm illustrated style, with golden-blond hair, slightly tanned skin, navy suit, long red tie and flag pin. White is keyed at runtime. Native aspect ratios vary by component so a horizontal pointing arm is not distorted into a portrait shape. `puppet19.py` registers and scales the neck and shoulder pivots; the original full-body PNG is no longer used by the renderer.

## Hinged briefcase layers

`case_closed.png`, `case_lid.png`, `case_inside.png`, `cover.png`.

These are invented cinematic props with consistent black leather and brass hardware. The clear cover is keyed through its interior as well as around its border. The red button is fictional and is never pressed; its glow, ring and clear cover are composited animation effects.

## Rebuilt backgrounds

`bg_hook.png`, `bg_football.png`, `bg_biscuit.png`, `bg_troops.png`, `bg_stockpile.png`, `bg_decision.png`, `bg_road.png`, `bg_beast.png`, `bg_codename.png` were edited to remove the president completely and reconstruct their rooms, troops, racks, seats or corridor. Other people are preserved. The football background also includes the requested fictional covered red button. Tarmac and refueling backgrounds already had no president and remain unchanged.

Pass-two images and documentation are preserved in `../_pass2_backup/`. Pass-one material remains in `../_pass1_backup/`.
