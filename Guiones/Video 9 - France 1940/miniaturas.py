"""Miniaturas A/B/C del Video 9 con el mapa real y los dibujos del canal (sin Codex)."""
import math, os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P))
import mapa as M
OUT = P.parents[1] / 'Miniatura' / 'France1940'; OUT.mkdir(parents=True, exist_ok=True)
F = r"C:\Windows\Fonts\ariblk.ttf"
def el(n, h, flip=False, rot=0):
    im = Image.open(P / '_prep' / f'cut_el_{n}.png').convert('RGBA'); s = h / im.height
    im = im.resize((int(im.width * s), h), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    # contorno blanco grueso para que se lea en pequeño
    a = im.getchannel('A'); from PIL import ImageFilter
    ring = a.filter(ImageFilter.MaxFilter(15)); st = Image.new('RGBA', im.size, (255, 255, 255, 0)); st.putalpha(ring)
    return Image.alpha_composite(st, im)
def base(v, fills):
    M.load()
    can, _ = M.render(v, [(M.country(n), c, a) for n, c, a in fills])
    return ImageEnhance.Brightness(can).enhance(1.15).convert('RGBA')
def word(can, s, xy, size, fill=(255, 214, 40), stroke=14):
    d = ImageDraw.Draw(can); f = ImageFont.truetype(F, size); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    d.text((xy[0] - (b[2] - b[0]) / 2, xy[1] - (b[3] - b[1]) / 2), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
def arrow(can, pts, col=(235, 45, 35), w=46):
    d = ImageDraw.Draw(can); d.line(pts, fill=(10, 10, 10), width=w + 18, joint='curve'); d.line(pts, fill=col, width=w, joint='curve')
    (ax, ay), (bx, by) = pts[-2], pts[-1]; g = math.atan2(by - ay, bx - ax); L = w * 2.4
    hd = [(bx + math.cos(g) * L, by + math.sin(g) * L), (bx + math.cos(g + 2.3) * L, by + math.sin(g + 2.3) * L), (bx + math.cos(g - 2.3) * L, by + math.sin(g - 2.3) * L)]
    d.polygon(hd, fill=col, outline=(10, 10, 10), width=8)
def paste(can, im, cx, cy): can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
FILL = [('Germany', (220, 50, 40), .35), ('Belgium', (245, 190, 75), .3)]
SICK = [(7.0, 50.15), (5.9, 49.95), (4.95, 49.72), (3.9, 49.82), (2.9, 49.98), (1.6, 50.15)]
# A — 6 WEEKS
v = M.View(3.6, 49.3, 7.5); can = base(v, FILL)
arrow(can, [v.P(*p) for p in SICK])
paste(can, el('german_tank', 400, flip=True), 1450, 380)
word(can, '6 WEEKS', (760, 850), 230)
can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT / '01_6WEEKS.png')
# B — THE FOREST
v = M.View(5.0, 49.9, 4.2); can = base(v, FILL); d = ImageDraw.Draw(can)
for i in range(70):
    x = 200 + (i * 263) % 1500; y = 160 + (i * 151) % 560; s = 46
    d.polygon([(x, y - 2.3 * s), (x - s, y), (x + s, y)], fill=(40, 120, 60), outline=(10, 30, 15), width=5)
arrow(can, [v.P(*p) for p in SICK[:4]])
for j in range(3): paste(can, el('german_tank', 250 - j * 40, flip=True), 1050 + j * 260, 560 - j * 40)
word(can, 'THE FOREST', (720, 900), 190)
can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT / '02_FOREST.png')
# C — NONE.
v = M.View(2.4, 48.9, 6); can = base(v, FILL); d = ImageDraw.Draw(can)
paste(can, el('general', 820), 1450, 600)
cx, cy, r = 640, 470, 270; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(10, 10, 10), width=64); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 50, 40), width=44)
d.line((cx - r * .7, cy + r * .7, cx + r * .7, cy - r * .7), fill=(10, 10, 10), width=64); d.line((cx - r * .7, cy + r * .7, cx + r * .7, cy - r * .7), fill=(235, 50, 40), width=44)
word(can, 'RESERVE?', (640, 470), 96, fill=(255, 255, 255), stroke=10)
word(can, 'NONE.', (640, 900), 210)
can.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT / '03_AUCUNE.png')
ims = [Image.open(OUT / f) for f in ['01_6WEEKS.png', '02_FOREST.png', '03_AUCUNE.png']]
sh = Image.new('RGB', (1280 * 3 + 320 * 3, 720), (30, 30, 30))
for i, im in enumerate(ims): sh.paste(im, (i * 1280, 0)); sh.paste(im.resize((320, 180)), (3840 + i * 320, 270))
sh.save(OUT / '_sheet.jpg', quality=80)
