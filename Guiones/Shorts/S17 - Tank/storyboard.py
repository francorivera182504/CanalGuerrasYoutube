"""S17 — "You're a tank. But literally." Motor del Video 9 en vertical + tanque Mark I protagonista (dibujos.py)."""
import os
_V9 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Video 9 - France 1940', 'storyboard.py')
exec(open(_V9, encoding='utf-8').read())
PLACES.update(LINCOLN=(-0.54, 53.23), SOMME=(2.83, 50.06), CAMBRAI=(3.23, 50.18), ENGLAND=(-1.6, 52.6), LONDON=(-0.13, 51.5))
FRONT = [(2.75, 51.25), (2.9, 50.75), (2.85, 50.35), (2.8, 50.0), (3.05, 49.7), (3.6, 49.42), (4.6, 49.28), (5.4, 49.15), (6.1, 48.7), (7.1, 47.7)]
VV = dict(somme=View(2.9, 50.05, 1.3), lincoln=View(-0.6, 52.9, 3.2), uk=View(0.3, 51.6, 6.5), front=View(3.3, 49.9, 4.5),
          cambrai=View(3.15, 50.15, 1.3))
BASE = dict(routes=[], tanks=None, tank='german_tank', labels=[], chars=[], names=[], bomb=None, fly=None, fill='none', variant=0, boff=0)
P = {
 '001': dict(view='somme', hero='mark1', hx=(.42, .6), fire='SOMME', front=True, labels=[]),
 '002': dict(view='lincoln', hero='mark1', hx=(.5, .5), labels=['LINCOLN'], chars=['tommy'], variant=1),
 '003': dict(view='lincoln', hero='tarp', hx=(.45, .55), labels=['LINCOLN'], chars=['tommy'], variant=1),
 '004': dict(view='uk', hero='mark1', hx=(.5, .5), reveal=True, labels=['LONDON']),
 '005': dict(view='somme', hero='mark1', hx=(.4, .6), buddy='tommy', front=True, labels=['SOMME']),
 '006': dict(view='somme', hero='mark1', hx=(.48, .52), heat=True, front=True, labels=['SOMME']),
 '007': dict(view='somme', hero='mark1', hx=(.5, .52), sparks=True, front=True, chars=['tommy'], labels=['SOMME']),
 '008': dict(view='front', pair=True, front=True, labels=['SOMME']),
 '009': dict(view='front', pair=True, flash=True, front=True, labels=['SOMME']),
 '010': dict(view='cambrai', swarm=True, fire='CAMBRAI', front=True, chars=['hands_up'], labels=['CAMBRAI']),
 '011': dict(view='front', hero='mark1', hx=(.5, .5), bob=True, front=True, chars=['tommy'], variant=1, labels=['SOMME']),
 '012': dict(view='front', hero='mark1', hx=(.42, .58), front=True, chars=['tommy', 'soldier'], labels=['SOMME']),
}
HS = 860  # ancho del tanque protagonista

def flash(can, x, y, r, al=230):
    fx = Image.new('RGBA', can.size); d = ImageDraw.Draw(fx)
    for s_, col in [(1, (255, 140, 30, al)), (.6, (255, 220, 90, al)), (.3, (255, 255, 225, 255))]:
        d.polygon([(x + math.cos(i * math.tau / 12) * r * s_ * (1.6 if i % 2 else .7), y + math.sin(i * math.tau / 12) * r * s_ * (1 if i % 2 else .5)) for i in range(12)], fill=col)
    return Image.alpha_composite(can.convert('RGBA'), fx).convert('RGB')

_base_action = action
def action(can, v, t, sid):
    can = _base_action(can, v, t, sid); p = PLANS[sid]; a, b = E.SC[sid]; u = t - a; dur = b - a; q = min(1, u / max(.5, dur))
    d = ImageDraw.Draw(can)
    if p.get('front'):  # línea de trincheras en zigzag
        pts = scr(v, FRONT); zz = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for i in range(8):
                f = i / 8; zz.append((lerp(x0, x1, f) + (9 if i % 2 else -9) * SCL, lerp(y0, y1, f)))
        d.line(zz, fill=(15, 15, 18), width=int(16 * SCL)); d.line(zz, fill=(150, 105, 60), width=int(9 * SCL))
    y0 = H * .40
    if p.get('hero'):
        x = W * lerp(p['hx'][0], p['hx'][1], ease(q, 'inout')); bob = 5 * math.sin(u * 12)
        sz = HS * (1 + .06 * math.sin(u * 5)) if p.get('bob') else HS
        if p.get('reveal') and u < .9: name = 'tarp'
        else: name = p['hero']
        if p.get('buddy'):  # un soldado camina al mismo paso: velocidad a pie
            paste(can, p['buddy'], 400, (x - 120, y0 + 330), t, a)
        paste(can, name, sz, (x, y0 + bob), t, a, gesture=False)
        if p.get('reveal') and .9 <= u < 1.6: can = blast(can, x, y0 + 120, u - .9, .5 * SCL)
        if p.get('heat'):
            d = ImageDraw.Draw(can)
            for j in range(6):
                xx = x - 300 + j * 110; ph = u * 3 + j
                d.line([(xx + 14 * math.sin(ph + k_ * .8), y0 - 190 - k_ * 22 - (u * 60 % 60)) for k_ in range(7)], fill=(255, 110, 50), width=7)
            for j in range(4):  # humo del escape
                age = (u * 1.3 + j * .5) % 2; r = 18 + age * 30
                d.ellipse((x - 110 + age * 40 - r, y0 - 230 - age * 110 - r, x - 110 + age * 40 + r, y0 - 230 - age * 110 + r), fill=(70, 70, 74))
        if p.get('sparks'):
            for j in range(3):
                ph = (u * 2.2 + j * .33) % 1
                if ph < .35:
                    hx_, hy_ = x - 180 + j * 190, y0 - 40 + (j % 2) * 90; can = flash(can, hx_, hy_, 34 * (1 - ph * 2), 200)
    if p.get('pair'):
        e = min(1, u / .6)
        xm, xf = W * .5 - (1 - ease(e)) * 600, W * .5 + (1 - ease(e)) * 600
        paste(can, 'mark1', 760, (xm, H * .25 + 4 * math.sin(u * 11)), t, a, gesture=False)
        paste(can, 'mark1f', 760, (xf, H * .54 + 4 * math.sin(u * 11 + 1)), t, a, gesture=False)
        txt(can, 'MALE', (W * .5, H * .25 + 250), 64, 'GOLD'); txt(can, 'FEMALE', (W * .5, H * .54 + 250), 64, 'GOLD')
        if p.get('flash'):
            ph = u % 1.4
            if ph < .3: can = flash(can, xm + 380 * .76 + 40, H * .25 - 260 * .76 * .56 + 300 * .56 * .76 + 20, 70 * (1 - ph / .3))
            if (u * 8) % 1 < .5: can = flash(can, xf + 260, H * .54 + 30, 26); can = flash(can, xf + 260, H * .54 + 75, 22)
    if p.get('swarm'):  # cientos de tanques cruzan la línea
        for j in range(9):
            row = j % 3; k_ = (u * .07 + j * .11) % 1
            x = W * (-.1 + 1.2 * k_); y = H * (.2 + row * .12) + (j // 3) * 30
            paste(can, 'mark1', 300, (x, y + 3 * math.sin(u * 12 + j)), t, a, gesture=False)
    return can

for sid, upd in P.items():
    PLANS[sid] = dict(BASE, **upd); E.STORY[sid]['view'] = VV[upd['view']]
    E.STORY[sid]['fill'] = []; E.STORY[sid]['fx'] = []
E.SFX[:] = [x for x in E.SFX if x.get('type') != 'boom']
E.SFX.append({'t': 0, 'type': 'boom', 'vol': .3})
for sid in E.ORDER:
    p = PLANS[sid]; a, b = E.SC[sid]
    if p.get('reveal'): E.SFX.append({'t': round(a + .9, 3), 'type': 'boom', 'vol': .25})
    if p.get('fire') and sid != '001': E.SFX.append({'t': round(a + .2, 3), 'type': 'boom', 'vol': .25})
    if p.get('flash'):
        tt = 0
        while tt < b - a: E.SFX.append({'t': round(a + tt, 3), 'type': 'boom', 'vol': .18}); tt += 1.4
    if p.get('swarm') or p.get('pair'): E.SFX.append({'t': round(a, 3), 'type': 'whoosh', 'vol': .1})
