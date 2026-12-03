# S19 President — completed fourth pass

Completed locally on 2026-12-03. No commit or upload was performed.

## Final exports

| File | Duration | Video | Size |
|---|---:|---|---:|
| `../../../Render/Shorts/S19_President.mp4` | 44.967 s | 1080 × 1920, 30 fps | 24,300,725 bytes |
| `../../../Render/Shorts/S19_upload.mp4` | 44.967 s | 1080 × 1920, 30 fps | **8,079,310 bytes (8.08 MB)** |

Upload encoding: H.264, slow preset, CRF 26, yuv420p, animation tuning, AAC 128 kb/s and faststart. No resolution reduction or bitrate-cap fallback was needed. Both exports passed full FFmpeg decoding.

The last spoken word ends at 43.773 s. The exported ending holds **1.194 s** afterward. The approximately 45-second result follows the latest request to remove the long ending hold.

## Changes

- Retired the repeated generic full-body puppet. The active renderer uses twelve distinct integrated scene illustrations with scene-specific poses, perspective, lighting and occlusion.
- Restored cohesive football, biscuit, troops, stockpile, decision, car, codename and seated-limo compositions. The president salutes among troops, holds a phone in the decision close-up, appears through the Beast's rear window and sits inside the limousine.
- Generated three new illustrations: leaning over the hook desk, waving on the aircraft stairs with shoes and hand touching the platform/rail, and a seated desk composition for the ending. Images are in `cartoon/v4/`; exact prompts and provenance are recorded in `cartoon/prompts_pass4.json` and `cartoon/prompts.md`.
- Added pose-specific native-image motion in `in_scene_motion_v4.py`: small head/torso movement, breathing and camera movement. Feathered interior masks keep original silhouettes, feet, seats, rail contacts and painted shadows anchored. These are subtle interior masks, not full-body cutouts with newly exposed backgrounds. This avoids floating edges, doubled limbs and mismatched mouth/arm patches.
- Kept the briefcase opening, latch sparks, red glow, safety-cover flip and hovering finger. `case19_v4.py` places the case on the desk from frame zero with a contact shadow and small settling shake. The president leans behind the desk; his foreground arm comes from the same illustration and overlays the opening lid. The finger does not press the button.
- Removed the white transition blend from `build_cartoon.py`. Scene changes are clean cuts.
- Preserved tag wording and cues; moved the hook, football and biscuit tags into safe areas. The biscuit label sits on the blank card. Hid the earliest near-zero tag scale to avoid a tiny black dash.
- Kept the refueling formation and cloud parallax.
- Shortened the ending and added a continuous camera push. Updated the sound renderer's total duration so the existing music fade fits the new endpoint.

## Preserved content

`guion.json`, `voz.wav` and `timeline.json` match the third-pass backup byte for byte. No TTS regeneration was necessary. Captions, all twelve script lines, SFX event times and SFX event volumes remain unchanged. The voice retains the approved “follows you everywhere you go” line.

Historical claims and sources remain in `factcheck.md`. The glowing red button remains a fictional visual prop, as disclosed in the existing factcheck and upload packaging.

## Visual review and validation

Before final rendering, generated and visually inspected **91 frames**, sampled every 0.5 seconds plus the last video frame. Reviewed all six larger contact pages, exact scene-cut pairs and additional hook samples at 0.3, 0.6, 1.0, 1.5 and 2.2 seconds.

Checked arm alignment, desk/case overlap, aircraft shoes and rail contact, rear car-window occlusion, seated limo perspective, faces and labels, opaque cuts and the ending. The conservative face/label check found **zero intersections** in dense samples.

After export, inspected six compressed key frames in `cartoon/v4/export_review.png`. Both final files decoded successfully. Upload audio measured **−15.17 LUFS integrated, −1.03 dBTP and 2.1 LU loudness range**. No additional loudness change was applied.

Review outputs:

- `review_contact_final.jpg`: final dense contact sheet, every 0.5 seconds.
- `cartoon/review_contact_final.jpg`: identical copy.
- `cartoon/v4/review/page_01.jpg` through `page_06.jpg`: larger review pages.
- `cartoon/v4/review/clean_cuts.jpg`: transition review.
- `validation.json`: timings, checks, preservation results, sizes and audio measurements.

## Corrections, failures and limitations

The rejected third-pass standing puppet is archived in `_pass3_backup/` and is no longer loaded. Earlier backups remain available.

Preview review led to corrections to hook framing/desktop continuation, the same-image foreground-arm mask and label placement. All three new image generations completed. No blocking image generation, rendering or export failure remains. An initial report-writing patch was rejected because it targeted the same file twice; the report was then written successfully.

Character motion is intentionally restrained and scene-specific. There is no forced lip-sync or mismatched gesture swap. This pass prioritizes cohesive illustration, stable contact points and clean silhouettes over large puppet movements.

## Rebuild

Run from this folder:

```powershell
python review_pass4.py
python build_cartoon.py
python export_upload.py
```

Inspect the review frames before final rendering when changing artwork or motion. Nothing was committed or uploaded.
