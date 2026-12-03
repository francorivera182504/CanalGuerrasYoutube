# S19 President — completed second pass

Completed locally on 2026-12-03. No commit or upload was performed. First-pass artwork, script, timing, validation and report are preserved in `_pass1_backup/`.

## Final exports

| File | Duration | Dimensions / frame rate | Size |
|---|---:|---|---:|
| `../../../Render/Shorts/S19_President.mp4` | 48.962 s | 1080×1920 / 30 fps | 30,710,339 bytes |
| `../../../Render/Shorts/S19_upload.mp4` | 48.962 s | 1080×1920 / 30 fps | **9,270,234 bytes (9.27 MB)** |

Both exports use H.264, yuv420p and AAC. The upload copy is below the strict decimal 10,000,000-byte limit. Its encoding used `libx264 -preset slow -crf 26 -pix_fmt yuv420p -tune animation -c:a aac -b:a 128k -movflags +faststart`. No bitrate cap or resolution reduction was needed.

## Character and artwork

Edited every production image containing the president, preserving its composition, warm textured cartoon style and fictional facial identity:

- `cartoon/bg_hook.png`
- `cartoon/bg_football.png`
- `cartoon/bg_biscuit.png`
- `cartoon/bg_troops.png`
- `cartoon/bg_stockpile.png`
- `cartoon/bg_decision.png`
- `cartoon/bg_road.png`
- `cartoon/bg_beast.png` — including the small president inside the rear window.
- `cartoon/bg_codename.png` — updated the background president while preserving the foreground dark-haired agent.
- `cartoon/spr_president.png`

The same fictional character now has golden-blond hair swept back and up, slightly tanned skin, a dark navy suit, a small US-flag lapel pin and a bright red tie. The tie extends clearly below the belt in the full-body sprite and codename scene. Natural pointing gestures appear in the stockpile and limousine interiors. The original expressive face remains fictional and respectful; no real person is named in narration or on screen.

Generated `cartoon/bg_refuel.png`: a full sunset-cloud scene with a tanker above the presidential 747-style receiver and a connected refueling boom. Scene 008 now uses this full scene, with slow formation drift and a separately composited, feathered foreground cloud band moving faster for parallax. Aircraft proportions and wing visibility are preserved during the vertical crop.

Used the built-in `image_gen.imagegen` tool for all ten character edits and the new full scene. No image API runner was used. Current production assets total **11 backgrounds and 3 sprites**, all **1024×1536**. Full prompts, source paths and references: `cartoon/prompts_pass2.json`; overview: `cartoon/prompts.md`.

## Script, facts, voice and timing

- Replaced all 12 `guion.json` texts with the owner-supplied lines **exactly**, including punctuation. Checked equality for every line. Final script: **130 words**.
- Rechecked `factcheck.md` against the new wording. No spoken line required alteration. “Nearly 3,750” rounds the official September 2023 stockpile of 3,748; scene 005 keeps **2023 STOCKPILE** fully visible from its first frame so the historical snapshot is not presented as an exact current count. This is not a deployed-warhead figure.
- Reconfirmed the USAF primary source for the pictured Air Force aircraft's call sign and VC-25A refueling capability. The video does not claim refueling with a president aboard is routine.
- Reran `Scripts/voz.py` at **+4%**, then `Scripts/short_join.py`, retaining `en-GB-RyanNeural`. Updated `audio/`, `voz.wav` and `timeline.json`. Narration timeline: **45.962 s**, followed by a three-second closing hold.
- Retimed tags from the new word boundaries. Labels remain readable for at least a second before their scene ends; the stockpile date is persistent. Camera motion, ending walk and sound cues use the new scene timing.
- Updated the pinned comment in `Paquete de subida (Codex).md` to explain the rounded warhead figure.

## Review and validation

- Rendered and inspected frames at **0, 0.5 and 1 second**, plus a frame from every later scene after its label entrances, and the ending. Additional scene 008 frames checked the refueling composition.
- Rebuilt **`review_contact_final.jpg`** in this folder and **`cartoon/review_contact_final.jpg`**. The two files match.
- Corrected two preview issues before final rendering: moved scene 002's label away from the face and reframed scene 004 to preserve both eyes in the 9:16 crop.
- Inspected all 12 scenes on the revised contact sheet. Checked the generated stockpile pointing hand and the small president in the car/codename scenes. White sprite mattes are removed by the existing renderer; the ending sprite has a ground-contact shadow.
- Rendered `build_cartoon.py`, then ran `export_upload.py`. Both completed MP4s passed a full `ffmpeg -v error -xerror` decode. `ffprobe` confirmed duration, dimensions, frame rate, codecs and pixel format.
- Extracted and visually reviewed compressed opening, stockpile, refueling and ending frames in `cartoon/export_review.png`.
- Upload audio measurement: approximately **−15.12 LUFS integrated**, **−1.35 dBTP true peak**, **4.4 LU loudness range**. This is a signal measurement, not a human listening review.
- Detailed metrics and scene-relative tag cues are saved in `validation.json`. `review_pass2.py` regenerates the review frames and contact sheets.

## Failures and limits

No tool, voice, render or export failure remained in this pass. All eleven image jobs completed. The two framing issues found in previews were corrected before the final render.

The refueling scene, generic briefcase contents, blank authentication card and storage racks are illustrations, not technical reconstructions. The animation uses 2D image transforms and cloud layers rather than an articulated character rig. First-pass recovery notes remain in `_pass1_backup/_codex_report.md`.

## Rebuild

From repository root:

```powershell
python Scripts/voz.py "Guiones/Shorts/S19 - President/guion.json" "Guiones/Shorts/S19 - President/audio" +4%
python Scripts/short_join.py "Guiones/Shorts/S19 - President"
```

From this folder:

```powershell
python review_pass2.py
python build_cartoon.py
python export_upload.py
```
