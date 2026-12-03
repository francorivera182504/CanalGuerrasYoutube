# S19 — You're the President of the United States

Completed locally on 2026-12-03. Nothing committed or uploaded.

## Finished videos

| File | Duration | Format | Size |
|---|---:|---|---:|
| `../../../Render/Shorts/S19_President.mp4` | 46.03 s | 1080×1920, 30 fps, H.264/yuv420p, AAC | 29,407,042 bytes |
| `../../../Render/Shorts/S19_upload.mp4` | 46.03 s | 1080×1920, 30 fps, H.264/yuv420p, AAC | **8,939,157 bytes (8.94 MB)** |

The upload copy is below the strict decimal 10,000,000-byte limit. Encoding used `libx264 -preset slow -crf 26 -pix_fmt yuv420p -tune animation -c:a aac -b:a 128k -movflags +faststart`. No resolution reduction or bitrate cap was needed.

## Work completed

- Wrote `guion.json`: 12 scenes, 119 words, English second-person narration. Opening: “You're the President of the United States, and the man behind you carries a briefcase that can unleash nuclear war.” The following line immediately clarifies that the football contains options, not a launch button. Ends with a comments question.
- Verified all factual claims and spoken numbers in `factcheck.md`, with linked sources and dates. Used the official **3,748-warhead September 2023 stockpile snapshot**, explicitly dated in speech and on screen. Also documented the approximately 3,700 estimate for 2026. Distinguished identity authentication codes from missile launch codes, conditional decision times from fixed countdowns, and driving security practice from law.
- Generated **10 portrait backgrounds and 3 white-matte sprites**, all **1024×1536**, using the built-in image generation tool. Saved every production asset in `cartoon/bg_*.png` and `cartoon/spr_*.png`. Used `refs/style_mask.png` for the first illustration and the resulting fictional president for continuity. No real president, real code name, party or readable image text was requested or used in the video. The prompt set is in `cartoon/prompts.md`.
- Ran the requested `Scripts/voz.py` workflow with `en-GB-RyanNeural` at `+4%`, followed by `Scripts/short_join.py`. Saved per-scene audio and word timings, `voz.wav`, and `timeline.json`. Final narration timeline: 43.03 s.
- Copied S18's scene file to `scenes19.py`, then replaced its scene logic. Updated `build_cartoon.py` to execute `scenes19.py` and output `S19_President.mp4`.
- Animated the opening case from frame zero with rapid opening, camera shake and red alarm pulse. Added camera pushes/pans, plane travel, a walking president, radio waves, light motes and yellow labels. Added a grounding shadow for the final walking sprite.
- Kept the existing caption system and added automatic width fitting for long three-word caption groups. Labels were moved away from eyes. Final question stays visible during the closing hold.
- Used quiet synthesized clicks, pulses and short low-volume aircraft effects. Extended the music bed through the final hold with a fade. Updated the local `short_sfx_v8.py` duration to match the renderer.
- Added `export_upload.py` for repeatable compression and technical validation.
- Wrote `Paquete de subida (Codex).md`: title, two alternatives, two-line description with three hashtags, tags, and pinned comment.

## Validation

- Ran `python build_cartoon.py --frame` at 0, 0.5, 1, one time in each later scene, and the ending. Inspected all 12 scenes on contact sheets, then inspected revised opening, ending and longest-caption frames.
- Final contact sheet: `cartoon/review_contact_final.jpg`. Compressed-export review strip: `cartoon/export_review.png`.
- Visually checked the compressed opening, stockpile caption and ending. Opening is populated at frame zero; case motion begins immediately. Character sprites have no white rectangular background in the composite.
- Both completed MP4s passed a full `ffmpeg -v error -xerror` decode. `ffprobe` confirmed duration, dimensions, frame rate, video codec, pixel format and audio codec. Details: `validation.json`.
- Measured upload audio: approximately **−15.25 LUFS integrated**, **−1.37 dBTP true peak**, **3.20 LU loudness range**. This was a signal measurement, not a human listening review.

## Failures, corrections and limits

- Initial voice generation failed because `guion.json` was temporarily written at the repository root instead of this Short folder. Moved it into this folder and reran successfully. A later hook-edit attempt also used the wrong working directory; corrected it before the final voice run.
- One image batch attempt failed with `invalid type: null, expected path string` because its reference-path state was not yet available. Set the reference path explicitly and reran successfully. All 13 production images were generated and copied here.
- One patch attempt could not delete and add the same path in a single operation. Applied the operations separately; final scene file is complete.
- Direct opening of the CRS PDF and USAF fact sheet returned tool access errors. Their indexed source text was available, and corroborating sources are linked in `factcheck.md`.
- Stopped preliminary renders to strengthen the hook, ground sprites and fix caption overflow. The final exports were rendered after these corrections. Intermediate preview JPEGs remain for review.
- The generated stockpile scene included the fictional president despite a no-people request. Retained it as an illustrative POV scene. Briefcase contents, warning lights, storage racks and refueling boom are artistic illustrations, not technical reconstructions of classified systems.
- Sprites retain their generated white/near-white matte PNGs. The prescribed S18 border-keying function removes that matte at runtime. Animation uses 2D transforms of these sprites, not articulated character rigging.
- No blocking failures remain. No browser publishing, platform upload, or git commit was performed.

## Rebuild

From repository root:

```powershell
python Scripts/voz.py "Guiones/Shorts/S19 - President/guion.json" "Guiones/Shorts/S19 - President/audio" +4%
python Scripts/short_join.py "Guiones/Shorts/S19 - President"
```

From this folder:

```powershell
python build_cartoon.py
python export_upload.py
```
