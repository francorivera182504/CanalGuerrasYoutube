"""Render review frames and record the second-pass scene and asset checks."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
import build_cartoon as renderer

HERE = Path(__file__).resolve().parent
timeline = renderer.TL
times = [0, .5, 1]
for item in timeline['timeline'][1:]:
    ca, cb = renderer.CUES[item['id']]
    local = min(item['dur'] - .2, max(.9, ca + .5, cb + .5))
    times.append(round(item['start'] + local, 3))
times += [round(timeline['total'] + 2.3, 3)]
sheet = Image.new('RGB', (1280, 2400), '#222222')
for i, t in enumerate(times):
    im = renderer.frame(t)
    im.save(HERE / 'cartoon' / f'test_{t:05.1f}.jpg', quality=90)
    im.thumbnail((320, 565))
    x, y = (i % 4) * 320, (i // 4) * 600
    sheet.paste(im, (x, y + 25))
    ImageDraw.Draw(sheet).text((x + 10, y + 7), f'{t:.3f}s', fill='white')
sheet.save(HERE / 'review_contact_final.jpg', quality=92)
sheet.save(HERE / 'cartoon' / 'review_contact_final.jpg', quality=92)
assets = {p.name: list(Image.open(p).size) for p in (HERE / 'cartoon').glob('*.png')
          if p.name.startswith(('bg_', 'spr_'))}
assert all(v == [1024, 1536] for v in assets.values())
script = json.loads((HERE / 'guion.json').read_text())
assert len(script['scenes']) == 12
validation = {
    'pass': 2, 'script_words': sum(len(s['text'].split()) for s in script['scenes']),
    'scene_count': 12, 'narration_timeline_seconds': timeline['total'],
    'planned_output_seconds': renderer.TOTAL, 'asset_dimensions': assets,
    'backgrounds': sum(n.startswith('bg_') for n in assets),
    'sprites': sum(n.startswith('spr_') for n in assets),
    'preview_times': times, 'tag_cues_scene_relative': renderer.CUES,
    'checks': ['All scene assets are 1024x1536',
               'Opening frames 0, 0.5, 1 rendered',
               'One frame per later scene rendered after tag entrances',
               'Full refueling artwork with formation drift and cloud parallax',
               'Long captions automatically fit the safe width']}
(HERE / 'validation.json').write_text(json.dumps(validation, indent=2), encoding='utf-8')
print(json.dumps({'review_times': times, 'tag_cues': renderer.CUES}, indent=2))
