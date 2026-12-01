"""Dibujos propios del S17: tanque Mark I romboide (macho / hembra / con lona) con trazo negro grueso como los stickmen."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parent / '_prep'; P.mkdir(exist_ok=True)
INK, BODY, DARK, TRACK = (18, 18, 20), (128, 122, 78), (96, 92, 58), (70, 66, 58)
S = 4  # supermuestreo

def hull(d, o=0):
    # romboide clÃ¡sico del Mark I visto de lado (coordenadas en 1000x520)
    return [(60, 290), (190, 95), (880, 95), (975, 150), (960, 205), (805, 470), (235, 470)]

def mark1(kind='male', tarp=False, eyes=True):
    w, h = 1000 * S, 560 * S; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    sc = lambda pts: [(x * S, y * S) for x, y in pts]
    pts = hull(d)
    d.polygon(sc(pts), fill=TRACK, outline=INK, width=18 * S)
    # banda de orugas: eslabones
    import math
    pp = pts + [pts[0]]
    for (ax, ay), (bx, by) in zip(pp, pp[1:]):
        n = int(math.dist((ax, ay), (bx, by)) / 30)
        for i in range(1, n):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n; cx, cy = 520 - x, 280 - y; L = math.hypot(cx, cy)
            d.line(sc([(x, y), (x + cx / L * 26, y + cy / L * 26)]), fill=INK, width=5 * S)
    # cuerpo interior
    body = [(130, 285), (225, 145), (850, 145), (900, 185), (780, 420), (260, 420)]
    d.polygon(sc(body), fill=BODY, outline=INK, width=12 * S)
    for x in (300, 470, 640):
        for y in (180, 360):
            d.ellipse(sc([(x - 7, y - 7), (x + 7, y + 7)]), fill=INK)
    # cabina delantera con visor
    d.rectangle(sc([(660, 40), (800, 100)]), fill=DARK, outline=INK, width=12 * S)
    # sponson (casamata lateral)
    sp = [(380, 250), (600, 250), (620, 300), (600, 430), (380, 430), (360, 300)]
    d.polygon(sc(sp), fill=DARK, outline=INK, width=12 * S)
    if kind == 'male':  # caÃ±Ã³n de 6 libras
        d.rectangle(sc([(600, 300), (790, 336)]), fill=(60, 60, 60), outline=INK, width=9 * S)
        d.rectangle(sc([(775, 292), (805, 344)]), fill=(60, 60, 60), outline=INK, width=8 * S)
    else:  # ametralladoras
        for y in (285, 345):
            d.rectangle(sc([(600, y), (735, y + 18)]), fill=(50, 50, 50), outline=INK, width=6 * S)
    # tubo de escape y ruedas de cola
    d.rectangle(sc([(330, 50), (352, 125)]), fill=(60, 60, 60), outline=INK, width=7 * S)
    d.line(sc([(70, 330), (15, 430)]), fill=INK, width=10 * S); [d.ellipse(sc([(cx - 34, 410), (cx + 34, 478)]), fill=TRACK, outline=INK, width=8 * S) for cx in (20, 70)]
    if eyes:
        for cx in (700, 760):
            d.ellipse(sc([(cx - 24, 46), (cx + 24, 94)]), fill=(255, 255, 255), outline=INK, width=6 * S)
            d.ellipse(sc([(cx - 4, 60), (cx + 16, 84)]), fill=INK)
    if tarp:  # lona encima con la mentira estampada
        tp = [(20, 320), (120, 40), (720, 20), (930, 90), (1000, 330), (940, 480), (60, 480)]
        d.polygon(sc(tp), fill=(176, 168, 140), outline=INK, width=16 * S)
        for x in (250, 480, 700): d.line(sc([(x, 30), (x - 40, 470)]), fill=(140, 132, 106), width=8 * S)
        f = ImageFont.truetype(r'C:\Windows\Fonts\ariblk.ttf', 92 * S)
        d.text((500 * S, 250 * S), 'WATER', font=f, fill=(40, 40, 40), anchor='mm')
        d.text((500 * S, 360 * S), 'TANK', font=f, fill=(40, 40, 40), anchor='mm')
    return im.resize((w // S, h // S), Image.LANCZOS)

mark1('male').save(P / 'cut_el_mark1.png')
mark1('female').save(P / 'cut_el_mark1f.png')
mark1('male', tarp=True).save(P / 'cut_el_tarp.png')
print('ok')

