# Image generation prompt set

Tool: built-in `image_gen.imagegen`, not the CLI or a paid API runner. Thirteen separate asset calls. `transparent_background: false`. Original images remain under `C:/Users/Franco/.codex/generated_images/01a23a5e-4a68-7e92-98cd-e21f52c9f451/`; production copies live here.

## Shared production specification

Use case: illustration-story. ONE portrait 1024x1536. Match reference style: detailed warm textured cartoon, thick dark brown outlines, rich amber lighting, deep warm shadows, expressive eyes. Consistent fictional president: middle-aged, tan skin, dark swept hair silver temples, thick eyebrows, rounded nose, clean shaven, navy suit, white shirt, muted teal tie. No real likeness, no text, numbers, logos or parties. Keep top 18% and bottom 25% useful for overlays.

The first image used `refs/style_mask.png` as a style-only reference. Later images referenced `bg_hook.png` for character and illustration continuity. The following scene specifications complete the shared prompt. Backgrounds were requested as full scenes; sprite backgrounds as pure #FFFFFF.

| Asset | Scene specification |
|---|---|
| bg_hook.png | Dramatic low-angle White House corridor. Fictional president waist-up at upper right, startled toward camera; anonymous uniformed aide at left behind him. Empty lower foreground for animated briefcase. Red alarm reflections, gold wall lamps, diagonal perspective. |
| bg_football.png | Extreme close-up open black leather football on polished desk. Generic handset, black binder and option folders, no launch button or readable text. President eyes soft-focus behind it. Warm red reflection. |
| bg_biscuit.png | President hand holds tiny plain ivory laminated authentication card with completely blank surface at chest height. Serious expressive face above, Oval Office amber background. |
| bg_troops.png | Expansive review: diverse service members in olive uniforms stretching into distance, American flag, president at right foreground saluting. Cinematic golden sunset, strong perspective, no weapons pointed at camera. |
| bg_stockpile.png | Nuclear storage facility with orderly gray reentry cones on racks. No missiles launching, wide dramatic perspective, amber industrial lights and red status lamps. No people requested; generated version retained the fictional president. |
| bg_decision.png | Extreme close-up anxious president with sweat bead, holding secure black telephone in dim situation room. Advisers blurred, red warning glow, analog clock without numbers, moral weight, no button. |
| bg_airforce.png | Majestic presidential 747-style blue-white jet parked on runway at sunset. Low angle from nose, stairs left, golden clouds. No writing, logos or foreground people. |
| bg_beast.png | Armored black presidential limousine with oversized heavy doors. Low three-quarter front angle on wet Washington avenue, sunset reflections. President visible through rear window, no badges, writing or logos. |
| bg_codename.png | Close-up anonymous suited agent speaking into wrist microphone at left, alert eyes and earpiece. President behind at right walking through sunlit White House colonnade. No letters. |
| bg_road.png | Armored limousine rear seat. Rueful expressive president at right; professional driver from behind at left through partition, hands on wheel, street through windshield, amber cabin, no writing. |
| spr_briefcase.png | Single isolated open leather briefcase, three-quarter front, lid raised, black binder, subtle warm red interior reflection but no glow outside silhouette. Fully visible with margins. PURE WHITE #FFFFFF. No people, legs, text or button. |
| spr_president.png | Isolated full-body president exactly as reference, walking with one leg forward, calm confident eyebrows, navy suit, white shirt, teal tie, black shoes. Entire body visible with margins. PURE WHITE #FFFFFF, no floor shadow, props or text. |
| spr_plane.png | Isolated blue-white presidential 747-style jet, airborne three-quarter side, nose right and slightly up, gear retracted, all wings and tail visible. Warm illustrated lighting. PURE WHITE #FFFFFF, no clouds, contrails, text, insignia or logos. |

Sprites retain their generated near-white matte files; the reused renderer removes the connected white border at runtime, preserving interior light areas. The refueling scene reuses the generated sky with the separately generated plane and a drawn illustrative tanker boom. Generated dimensions are checked in `validation.json`.
