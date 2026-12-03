Second pass on this S19 Short (same folder, same pipeline). Do it all yourself, then update ./_codex_report.md.

1. TRUMP NODS (owner request): the fictional president must carry SUBTLE references to Donald Trump without being an obvious portrait and without naming him: golden-blond hair swept back and up, a long bright red tie (hanging low past the belt), dark navy suit with a small US-flag lapel pin, slightly tanned skin, and when it fits an expressive pointing finger or a confident pursed-lip expression. Keep it respectful (no mocking, no exaggerated caricature). Re-generate/edit EVERY image where the president appears (bg_hook, bg_football if he is in it, bg_biscuit, bg_troops, bg_stockpile, bg_decision, bg_road, spr_president, and the car/codename scenes if he shows) so he is the same character everywhere. Keep composition and style of the current images.

2. Stronger script. Replace guion.json texts with exactly these 12 lines, then re-run the voice (voz.py +4% and short_join.py as before):
001 You're the President of the United States, and the man behind you carries a briefcase that can unleash nuclear war.
002 It's called the football. Inside: attack plans, not a big red button.
003 In your pocket, the biscuit: a card with codes that prove it's really you.
004 You command about one point three million active-duty troops.
005 And nearly three thousand seven hundred and fifty nuclear warheads.
006 If missiles are coming, you may have only minutes to decide.
007 Your plane only becomes Air Force One when you step aboard.
008 It can even refuel in midair.
009 Your armored limousine is nicknamed the Beast.
010 Secret Service agents talk about you using a code name.
011 And yet, you usually can't drive yourself on public roads.
012 Would you take this job? Tell me in the comments.
(Check factcheck.md still supports them; fix only if a line is wrong.)

3. Scene 008 (midair refueling) looks empty: make a proper full scene (bg_refuel.png: a tanker aircraft above refueling the presidential 747-style jet through a boom, sunset clouds, same style) and animate it (slow drift, cloud parallax).

4. Re-time all scene tags/animations in scenes19.py to the new timeline, test frames (0, 0.5, 1 and one per scene), fix issues, render, export ../../../Render/Shorts/S19_upload.mp4 under 10 MB, write review_contact_final.jpg again. Do not commit or upload.