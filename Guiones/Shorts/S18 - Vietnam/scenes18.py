B = {n: bg(f'bg_{n}.png') for n in ['heli', 'airliner', 'calendar', 'jungle', 'tunnel', 'rations', 'radio', 'home']}
S = {n: sprite(f'soldier_{n}.png') for n in ['pack', 'jam']}

def rain(can, u):
    d = ImageDraw.Draw(can)
    for j in range(60):
        x = (j * 197 + u * 90) % W; y = (j * 331 + u * 1400) % H
        d.line((x, y, x - 8, y + 40), fill=(200, 215, 235), width=3)

def notes(can, u):
    d = ImageDraw.Draw(can)
    for j in range(5):
        a = (u * .45 + j * .2) % 1; x = 600 + j * 70 + 60 * math.sin(u * 2 + j); y = 900 - a * 600
        r = 20; d.ellipse((x - r, y - r * .75, x + r, y + r * .75), fill=(255, 230, 120), outline=(30, 30, 30), width=4)
        d.line((x + r - 3, y, x + r - 3, y - 80), fill=(30, 30, 30), width=7)

def heat(can, u):
    d = ImageDraw.Draw(can)
    for j in range(7):
        x = 120 + j * 140; ph = u * 3 + j
        d.line([(x + 16 * math.sin(ph + k * .9), 520 - k * 34 - (u * 70 % 70)) for k in range(8)], fill=(255, 140, 60), width=8)

GY = H * .56
def scene(sid, u, dur):
    bob = 6 * math.sin(u * 9)
    if sid == '001':  # gancho: el helicóptero ya está ahí, sacudida y polvo desde el cuadro 0
        can = camera(B['heli'], u, (1.14, 1.0), pan=(0, -40), shake_age=u * .9)
        d = ImageDraw.Draw(can)
        for j in range(10):  # hierba aplastada por las aspas
            a = (u * 1.6 + j * .1) % 1; x = W / 2 + (j - 4.5) * 120 * (1 + a); y = 1180 + a * 120
            d.line((x, y, x + (j - 4.5) * 30 * a, y - 70), fill=(110, 150, 60), width=10)
        tag(can, 'AGE 22', 540, 360, u - 2.2, size=64); tag(can, '1 YEAR', 540, 1320, u - 3.6, size=54)
    elif sid == '002':
        can = camera(B['airliner'], u, (1.0, 1.07))
        tag(can, 'CIVILIAN AIRLINER', 540, 360, u - 1.4, size=54); tag(can, '1968', 820, 1320, u - .3, size=60)
    elif sid == '003':
        can = camera(B['calendar'], u, (1.0, 1.1))
        tag(can, '365 DAYS', 540, 360, u - 1.0, size=66)
    elif sid == '004':
        can = camera(B['jungle'], u, (1.0, 1.04)); heat(can, u)
        x = 180 + 600 * u / dur; put(can, spr('pack', 560), x, GY + 8 * abs(math.sin(u * 5)))
        tag(can, '30 KG', 540, 380, u - 1.0, point=(x - 60, GY - 230), size=66)
    elif sid == '005':
        can = camera(B['jungle'], u, (1.04, 1.0))
        k = u % 1.6; put(can, spr('jam', 640, rot=int(4 * math.sin(u * 14)) if k < .4 else 0), W / 2, GY - 20)
        tag(can, 'JAMMED!', 540, 380, u - 1.2, size=72)
    elif sid == '006':
        can = camera(B['tunnel'], u, (1.0, 1.0), pan=(0, 0))
        can = camera(B['tunnel'], 0, (1.0, 1.0), pan=(0, 0)) if False else can
        # paneo hacia abajo: de la superficie a los túneles
        z = 1.0; im = B['tunnel']; cw, ch = W, H; dy = (im.height - ch) * ease(u / max(1, dur - .5))
        can = im.crop((int((im.width - cw) / 2), int(dy), int((im.width - cw) / 2 + cw), int(dy + ch))).convert('RGBA')
        tag(can, 'CU CHI', 540, 330, u - .4, size=64); tag(can, 'TUNNELS', 540, 1320, u - 2.2, size=60)
    elif sid == '007':
        can = camera(B['heli'], u, (1.0, 1.08), pan=(0, 30))
        tag(can, 'HOT FOOD', 540, 380, u - 2.6, size=64)
    elif sid == '008':
        can = camera(B['rations'], u, (1.0, 1.1))
        tag(can, 'P-38', 760, 360, u - 2.4, size=72); tag(can, 'C-RATIONS', 300, 1320, u - .8, size=54)
    elif sid == '009':
        can = camera(B['radio'], u, (1.0, 1.08)); notes(can, u)
        tag(can, 'MUSIC FROM HOME', 540, 360, u - 1.2, size=54)
    elif sid == '010':
        can = camera(B['jungle'], u, (1.06, 1.0))
        d = ImageDraw.Draw(can)
        for j in range(30):  # hileras de cascos: una multitud que crece
            if j / 30 < u / 2.5:
                x = 160 + (j % 6) * 152; y = 700 + (j // 6) * 125 + (j % 2) * 20
                d.ellipse((x - 40, y + 4, x + 40, y + 84), fill=(245, 205, 170), outline=(25, 25, 25), width=5); d.ellipse((x - 22, y + 34, x - 8, y + 50), fill=(25, 25, 25)); d.ellipse((x + 8, y + 34, x + 22, y + 50), fill=(25, 25, 25))
                d.chord((x - 56, y - 30, x + 56, y + 70), 180, 360, fill=(85, 105, 55), outline=(25, 25, 25), width=6)
        tag(can, '2.7 MILLION', 540, 360, u - .6, size=66)
        tag(can, '58,000+ DIED', 540, 1320, u - 3.6, size=62)
    elif sid == '011':
        can = camera(B['home'], u, (1.0, 1.08)); rain(can, u)
        tag(can, 'NO PARADE', 540, 360, u - 1.6, size=66)
    else:
        can = camera(B['calendar'], u, (1.1, 1.0))
        tag(can, '365 DAYS?', 540, 360, u - .5, size=70)
    return can

EVENTS = lambda SC: ([{'t': 0, 'type': 'planes', 'vol': .35, 'd': SC['001'][1] + 1}] +
    [{'t': round(SC[s][0], 3), 'type': 'whoosh', 'vol': .08} for s in SC] +
    [{'t': round(SC[s][0] + dt, 3), 'type': ty, 'vol': .2, 'd': 2} for s, dt, ty in
     [('003', 1.0, 'click'), ('003', 2.0, 'click'), ('005', 1.2, 'click'), ('007', 0, 'planes'), ('008', 2.4, 'pop'),
      ('010', .6, 'pop'), ('012', .5, 'pop'), ('001', 2.2, 'pop'), ('002', 1.4, 'pop')]])
