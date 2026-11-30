"""Video 9 — La caída de Francia (1940). Mapas reales a pantalla completa, rutas que se dibujan,
tanques que avanzan por ellas, aviones que bombardean con explosión procedural y personajes con gesto."""
import math, os
from PIL import Image, ImageDraw
import engine as E
from engine import View, lerp, ease

VIEWS = dict(europe=View(8, 50.5, 30), france=View(3, 47.3, 15), north=View(4.2, 50.3, 8), ardennes=View(5.1, 50.0, 5),
             sedan=View(4.6, 49.85, 4.2), channel=View(2.4, 50.6, 6), dunkirk=View(1.9, 51.0, 4), paris=View(2.4, 48.6, 7),
             east=View(6.0, 49.0, 9), uk=View(1.0, 50.3, 9))
PLACES = dict(PARIS=(2.35, 48.86), SEDAN=(4.94, 49.70), DINANT=(4.91, 50.26), ABBEVILLE=(1.83, 50.11), DUNKIRK=(2.38, 51.03),
              DOVER=(1.31, 51.13), LONDON=(-0.13, 51.5), BERLIN=(13.4, 52.52), BRUSSELS=(4.35, 50.85), ROTTERDAM=(4.48, 51.92),
              **{'EBEN-EMAEL': (5.68, 50.80)}, ARRAS=(2.78, 50.29), COMPIEGNE=(2.83, 49.42), VICHY=(3.43, 46.13), MONTCORNET=(4.02, 49.69),
              WARSAW=(21.0, 52.23), ARDENNES=(5.6, 50.05), BELGIUM=(4.6, 50.6), GERMANY=(9.5, 51.0), FRANCE=(2.4, 47.0),
              BRITAIN=(-1.5, 52.3), NETHERLANDS=(5.6, 52.3), LUXEMBOURG=(6.13, 49.61), ITALY=(11.0, 44.2), MEUSE=(4.75, 49.95), ROME=(12.5, 41.9))
R = dict(
    SICKLE=[(7.0, 50.15), (5.9, 49.95), (4.95, 49.72), (3.9, 49.82), (2.9, 49.98), (1.83, 50.11), (1.55, 50.2)],
    NL=[(7.0, 52.0), (5.9, 51.85), (4.48, 51.92)], BE=[(6.6, 50.9), (5.68, 50.80), (4.6, 50.78)],
    DYLE=[(3.0, 50.35), (3.9, 50.55), (4.55, 50.72)], DYLE2=[(2.6, 50.75), (3.6, 50.95), (4.4, 51.15)],
    ROT1=[(1.9, 49.9), (2.2, 49.3), (2.35, 48.86), (1.5, 47.5), (0.4, 46.3)], ROT2=[(4.3, 49.5), (4.1, 48.4), (4.5, 47.0), (4.8, 45.8)],
    P1914=[(6.8, 51.25), (5.2, 50.95), (3.6, 50.6), (2.6, 49.4)], DYNAMO=[(2.38, 51.03), (1.31, 51.13)],
    ARRAS=[(2.3, 50.5), (2.78, 50.29), (3.0, 50.15)], GAULLE=[(3.55, 49.45), (4.0, 49.68)], POLAND=[(14.6, 52.4), (18.5, 52.3), (21.0, 52.23)],
    ITALY=[(7.9, 44.6), (7.2, 44.0)], FLY=[(-0.13, 51.5), (2.35, 48.86)], CRASH=[(7.0, 51.4), (4.48, 51.03)],
    RETREAT=[(4.4, 50.8), (3.4, 50.9), (2.5, 51.0)])
MAGINOT = [(5.4, 49.5), (6.2, 49.4), (7.0, 49.15), (7.95, 49.05), (8.2, 48.95), (7.8, 48.5), (7.6, 47.6)]
DEMARC = [(-1.3, 43.2), (-0.4, 45.5), (0.3, 46.6), (1.0, 47.3), (2.0, 47.0), (3.5, 46.6), (4.8, 46.6), (6.0, 46.3)]
RED, BLUE, GOLD = (235, 55, 45), (70, 150, 255), (245, 190, 75)
PLANS = {}; CACHE = {}
W, H = E.W, E.H; VERT = H > W; SCL = 1.5 if VERT else 1.0
FILL = dict(france=[('France', (70, 120, 230), .22)], de=[('Germany', (220, 50, 40), .24)],
            all=[('Germany', (220, 50, 40), .22), ('Belgium', (245, 190, 75), .2), ('Netherlands', (245, 190, 75), .18), ('Luxembourg', (245, 190, 75), .2)])

# ---------- reglas: (palabras clave, cambios) en orden; la última que coincide manda ----------
CH = {'I': dict(view='north', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'PARIS', 'ABBEVILLE'], fill='all'),
      'II': dict(view='east', mag=True, labels=['LUXEMBOURG', 'BELGIUM', 'GERMANY'], chars=['general'], fill='all'),
      'III': dict(view='europe', labels=['GERMANY', 'FRANCE', 'BRITAIN'], chars=['soldier'], fill='all'),
      'IV': dict(view='north', routes=[('NL', RED), ('BE', RED), ('DYLE', BLUE), ('DYLE2', BLUE)], tanks='BE', labels=['BRUSSELS', 'ROTTERDAM', 'SEDAN'], fill='all'),
      'V': dict(view='sedan', bomb='SEDAN', labels=['SEDAN', 'MEUSE'], fill='all'),
      'VI': dict(view='channel', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['ABBEVILLE', 'ARRAS', 'DUNKIRK'], fill='all'),
      'VII': dict(view='dunkirk', ships=True, labels=['DUNKIRK', 'DOVER'], fill='all'),
      'VIII': dict(view='paris', routes=[('ROT1', RED), ('ROT2', RED)], tanks='ROT1', labels=['PARIS', 'COMPIEGNE'], fill='all'),
      'IX': dict(view='france', routes=[('SICKLE', RED), ('DYLE', BLUE)], tanks='SICKLE', labels=['SEDAN', 'PARIS', 'DUNKIRK'], fill='all')}
RULES = [
    (['tenth of may', 'netherlands, belgium'], dict(view='north', routes=[('NL', RED), ('BE', RED), ('SICKLE', RED)], tanks='BE', labels=['ROTTERDAM', 'BRUSSELS', 'SEDAN'])),
    (['crossing the river meuse', 'meuse at sedan'], dict(view='sedan', bomb='SEDAN', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'MEUSE'])),
    (['english channel', 'reached the sea', 'racing towards'], dict(view='channel', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['ABBEVILLE', 'SEDAN'])),
    (['marching through paris', 'entered paris'], dict(view='paris', routes=[('ROT1', RED)], tanks='ROT1', labels=['PARIS'], chars=['soldier_de'])),
    (['armistice'], dict(view='paris', labels=['COMPIEGNE', 'PARIS'], chars=['hitler', 'general'], prop='paper', routes=[], tanks=None)),
    (['six weeks', 'one of the largest armies', 'powerful ally', 'months of warning', 'collapse so fast', 'chain of them', 'a wall, a forest'],
     dict(view='france', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['PARIS', 'SEDAN', 'DUNKIRK'])),
    (['more tanks than germany'], dict(duel=True, routes=[], tanks=None)),
    (['powerful ally'], dict(view='uk', labels=['LONDON', 'PARIS'], chars=['tommy'])),
    (['wall, a forest'], dict(view='east', mag=True, labels=['ARDENNES'], routes=[('SICKLE', RED)])),
    (['1918', 'first world war', 'soil', 'never happen again'], dict(view='east', mag=False, chars=['soldier'], labels=['PARIS', 'GERMANY'])),
    (['maginot', 'underground', 'too costly', 'whole frontier', 'ended near luxembourg', 'hold the east'], dict(view='east', mag=True)),
    (['belgium, a neutral', 'stay out of the war', 'as it had in 1914', 'simple on paper'], dict(view='north', mag=True, routes=[('P1914', RED)], tanks='P1914', labels=['BELGIUM', 'BRUSSELS', 'PARIS'], chars=[])),
    (['rush north'], dict(view='north', mag=True, routes=[('DYLE', BLUE), ('DYLE2', BLUE)], tanks='DYLE', tank='french_tank', labels=['BELGIUM', 'BRUSSELS'], chars=[])),
    (['ardennes, a region', 'long time to get through', 'perhaps weeks', 'most expensive mistake'], dict(view='ardennes', forest=True, labels=['ARDENNES', 'SEDAN', 'MEUSE'], chars=['general'])),
    (['september 1939', 'invaded poland'], dict(view='europe', routes=[('POLAND', RED)], tanks='POLAND', labels=['BERLIN', 'WARSAW', 'PARIS', 'LONDON'], chars=[])),
    (['very little happened', 'phoney war'], dict(view='east', mag=True, chars=['soldier', 'soldier_de'], labels=['GERMANY', 'LUXEMBOURG'])),
    (['methodical', 'step by step', 'telephone', 'no radios', 'slow war'], dict(view='france', chars=['general'], wires=True, labels=['PARIS'])),
    (['prepared differently', 'panzer divisions', 'had radios', 'one by one'], dict(view='europe', chars=['soldier_de'], radio=True, routes=[('SICKLE', RED)], tanks='SICKLE', labels=['GERMANY'])),
    (['plan of 1914', 'central belgium'], dict(view='north', routes=[('P1914', RED)], tanks='P1914', labels=['BELGIUM', 'PARIS'], chars=[])),
    (['crash-landed', 'learned what'], dict(view='north', fly='CRASH', prop='paper', labels=['BELGIUM'], chars=[])),
    (['manstein', 'heaviest blow', 'hitler liked', 'bait', 'real knife'], dict(view='north', routes=[('BE', RED), ('SICKLE', RED)], tanks='SICKLE', forest=True, labels=['ARDENNES', 'SEDAN'], chars=['general'])),
    (['hitler liked'], dict(chars=['hitler'])),
    (['offensive began', 'paratroopers', 'struck airfields'], dict(view='north', routes=[('NL', RED), ('BE', RED)], fly='NL', bomb='ROTTERDAM', labels=['ROTTERDAM', 'BRUSSELS'])),
    (['eben-emael', 'fort had fallen'], dict(view='ardennes', routes=[('BE', RED)], fly='BE', bomb='EBEN-EMAEL', labels=['EBEN-EMAEL', 'BRUSSELS'], tanks=None)),
    (['followed their plan', 'expeditionary', 'dyle', 'mobile units', 'into the trap', 'looked exactly like'], dict(view='north', routes=[('DYLE', BLUE), ('DYLE2', BLUE), ('BE', RED)], tanks='DYLE', tank='french_tank', labels=['BRUSSELS', 'BELGIUM'])),
    (['into the trap'], dict(routes=[('DYLE', BLUE), ('DYLE2', BLUE), ('SICKLE', RED)])),
    (['faced north', 'columns of tanks', 'traffic', 'perfect target', 'reports about columns'], dict(view='ardennes', forest=True, column=True, routes=[('SICKLE', RED)], tanks=None, labels=['ARDENNES', 'LUXEMBOURG'])),
    (['heavy artillery', 'twelfth of may', 'second-line', 'about to face'], dict(view='sedan', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'MEUSE'], chars=['soldier'])),
    (['wave after wave', 'sirens', 'nerves', 'pinned down', 'allied bombers'], dict(bomb='SEDAN', fly=None)),
    (['rubber boats', 'heights above', 'built bridges'], dict(view='sedan', routes=[('SICKLE', RED)], tanks='SICKLE', bomb=None, labels=['SEDAN', 'MEUSE'], chars=['soldier_de'])),
    (['dinant', 'rommel had'], dict(view='ardennes', routes=[('SICKLE', RED)], tanks='SICKLE', bomb=None, labels=['DINANT', 'SEDAN'])),
    (['ghost division'], dict(view='ardennes', routes=[('SICKLE', RED)], tanks='SICKLE', bomb=None, fly=None, labels=['DINANT', 'SEDAN'])),
    (['false rumour', 'panic'], dict(bomb=None, chars=['soldier', 'hands_up'])),
    (['counterattacks were launched', 'meuse front had broken'], dict(view='ardennes', bomb=None, routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'DINANT'])),
    (['reynaud, telephoned', 'we have been defeated'], dict(view='uk', bomb=None, routes=[], tanks=None, chars=['leader', 'thinker'], phone=True, labels=['PARIS', 'LONDON'])),
    (['did not turn south', 'turned west'], dict(view='france', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['PARIS', 'ABBEVILLE', 'SEDAN'])),
    (['senior commanders became nervous', 'stop and wait', 'guderian'], dict(chars=['soldier_de'])),
    (['churchill flew', 'strategic reserve', 'aucune', 'none.', 'no large reserve', 'burning documents'], dict(view='paris', fly='FLY', routes=[], tanks=None, labels=['PARIS', 'LONDON'], chars=['thinker', 'general'])),
    (['aucune', 'none.', 'no large reserve'], dict(fly=None, empty=True)),
    (['burning documents'], dict(fly=None, fire='PARIS', chars=['leader'])),
    (['de gaulle led', 'montcornet', 'french tanks could do'], dict(view='channel', routes=[('SICKLE', RED), ('GAULLE', BLUE)], tanks='GAULLE', tank='french_tank', labels=['MONTCORNET', 'SEDAN'], chars=[])),
    (['replaced by general maxime', 'too late'], dict(view='paris', chars=['general', 'general'], routes=[], tanks=None)),
    (['cut off', 'sickle cut'], dict(view='france', routes=[('SICKLE', RED), ('DYLE', BLUE)], tanks='SICKLE', cut=True, labels=['ABBEVILLE', 'DUNKIRK', 'PARIS'])),
    (['arras', 'rommel\'s division', 'local blow'], dict(view='channel', routes=[('SICKLE', RED), ('ARRAS', BLUE)], tanks='ARRAS', tank='french_tank', labels=['ARRAS', 'ABBEVILLE'])),
    (['pushed back', 'only one major port'], dict(view='channel', routes=[('SICKLE', RED), ('RETREAT', BLUE)], tanks='RETREAT', tank='french_tank', labels=['DUNKIRK', 'ARRAS'])),
    (['ordered to halt', 'confirmed by hitler', 'needed repairs', 'halt lasted', 'precious time'], dict(view='dunkirk', ships=False, halt=True, routes=[('RETREAT', BLUE)], labels=['DUNKIRK', 'CALAIS'] if False else ['DUNKIRK'], chars=['hitler'])),
    (['precious time'], dict(chars=['tommy'])),
    (['belgium surrendered'], dict(view='north', ships=False, chars=['hands_up'], labels=['BELGIUM', 'DUNKIRK'])),
    (['rearguard'], dict(ships=True, bomb='DUNKIRK', chars=['soldier'])),
    (['heavy equipment', 'not won by evacuations'], dict(ships=False, wreck=True, chars=['thinker'])),
    (['still had an army', 'fifth of june', 'fought very hard', 'too thin'], dict(view='paris', routes=[('ROT1', RED), ('ROT2', RED)], tanks='ROT2', labels=['PARIS', 'COMPIEGNE'])),
    (['government left paris', 'italy declared'], dict(view='france', routes=[('ITALY', RED), ('ROT1', RED)], tanks='ROT1', labels=['PARIS', 'ITALY'], chars=[])),
    (['millions of civilians'], dict(view='paris', refugees=True, routes=[], tanks=None, labels=['PARIS'])),
    (['reynaud resigned', 'pétain', 'asked germany for terms'], dict(view='france', chars=['leader', 'general'], routes=[], tanks=None, labels=['PARIS', 'VICHY'])),
    (['bbc radio', 'keep fighting'], dict(view='uk', chars=['general'], radio=True, labels=['LONDON', 'PARIS'], routes=[], tanks=None)),
    (['railway carriage'], dict(carriage=True)),
    (['occupied the north', 'vichy ran', 'prisoners of war'], dict(view='france', demarc=True, routes=[], tanks=None, labels=['PARIS', 'VICHY'], chars=[])),
    (['prisoners of war'], dict(chars=['pow', 'pow'])),
    (['more soldiers or better tanks', 'roughly comparable', 'how those forces'], dict(duel=True, routes=[], tanks=None, chars=[])),
    (['slow, methodical'], dict(view='france', chars=['general'], wires=True)),
    (['concentrated its strongest', 'weak spot', 'too slow', 'day or two too late'], dict(view='north', routes=[('DYLE', BLUE), ('SICKLE', RED)], tanks='SICKLE')),
    (['luck mattered', 'gamble', 'turn a gamble'], dict(view='ardennes', forest=True, column=True, routes=[('SICKLE', RED)], tanks=None, bomb='SEDAN')),
    (['changed the whole war', 'left alone', 'four more years', 'normandy'], dict(view='europe', routes=[], tanks=None, fill='de_europe', labels=['LONDON', 'BERLIN', 'PARIS'], chars=['tommy'])),
    (['here is the question', 'better army', 'tell me what you think'], dict(view='france', chars=['general', 'soldier_de'], routes=[('SICKLE', RED)], tanks='SICKLE')),
]
NAMES = {'reynaud': ('leader', 'REYNAUD'), 'churchill': ('thinker', 'CHURCHILL'), 'gamelin': ('general', 'GAMELIN'), 'weygand': ('general', 'WEYGAND'),
         'manstein': ('general', 'MANSTEIN'), 'hitler': ('hitler', 'HITLER'), 'guderian': ('soldier_de', 'GUDERIAN'), 'rommel': ('soldier_de', 'ROMMEL'),
         'pétain': ('general', 'PÉTAIN'), 'de gaulle': ('general', 'DE GAULLE')}

def plan(sid):
    s = E.G[sid]; txt = s['text'].lower(); ch = s['chapter'].split('.')[0]
    p = dict(view='france', routes=[], tanks=None, tank='german_tank', labels=[], chars=[], fill='all', bomb=None, fly=None)
    p.update(CH.get(ch, {}))
    for keys, upd in RULES:
        if any(k in txt for k in keys): p.update(upd)
    if p.get('bomb') and not p.get('fly'): p['fly'] = 'DIVE'
    tags = []
    for k, (asset, name) in NAMES.items():
        if k in txt: tags.append((asset, name))
    if tags: p['chars'] = [a for a, _ in tags[:2]]; p['names'] = [n for _, n in tags[:2]]
    if len(p['chars']) == 1 and p['chars'][0] == 'thinker' and 'churchill' in txt and 'reynaud' in txt: p['chars'] = ['leader', 'thinker']
    p['variant'] = E.ORDER.index(sid) % 4
    if not tags and p['chars']:
        pools = dict(general=['general', 'scout', 'thinker', 'soldier'], soldier=['soldier', 'tommy', 'scout', 'soldier'], soldier_de=['soldier_de', 'hitler', 'soldier_de', 'hitler_shock'])
        p['chars'] = [pools.get(c, [c] * 4)[(p['variant'] + j) % 4] for j, c in enumerate(p['chars'])]
    return p

# ---------- dibujo ----------
def paste(can, name, size, xy, t, a, flip=False, gesture=True, rot=0):
    im, _ = E.icon('el_' + name, int(size) // 4 * 4, flip)
    if gesture:
        ang = round(2.5 * math.sin((t - a) * 2.3 + size) * 2) / 2 + rot
        key = (name, int(size) // 4, flip, ang)
        if key not in CACHE:
            if len(CACHE) > 300: CACHE.clear()
            CACHE[key] = im.rotate(ang, Image.Resampling.BICUBIC, expand=True)
        im = CACHE[key]
    elif rot: im = im.rotate(rot, Image.Resampling.BICUBIC, expand=True)
    can.paste(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)), im)

def txt(can, s, xy, size=32, col='WHITE'): E.put_text(can, s, size, col, xy[0], xy[1], 0, -99, stroke=5, pop=False)

def along(pts, k):
    """punto y dirección a fracción k de una polilínea en pantalla."""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) or 1; d = max(0, min(1, k)) * tot
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l or l == L[-1]:
            u = d / max(l, 1e-6); return (lerp(a[0], b[0], u), lerp(a[1], b[1], u)), (b[0] - a[0], b[1] - a[1])
        d -= l
    return pts[-1], (1, 0)

def route(d, pts, k, col, w=13):
    if k <= 0: return
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L); d_ = k * tot; out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d_ >= l: out.append(b); d_ -= l
        else: u = d_ / max(l, 1e-6); out.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u))); break
    d.line(out, fill=(15, 15, 18), width=w + 8, joint='curve'); d.line(out, fill=col, width=w, joint='curve')
    (bx, by) = out[-1]; (ax, ay) = out[-2] if len(out) > 1 else (bx - 1, by)
    ang = math.atan2(by - ay, bx - ax); Lh = w * 2.6
    head = [(bx + math.cos(ang) * Lh, by + math.sin(ang) * Lh), (bx + math.cos(ang + 2.3) * Lh, by + math.sin(ang + 2.3) * Lh),
            (bx + math.cos(ang - 2.3) * Lh, by + math.sin(ang - 2.3) * Lh)]
    d.polygon(head, fill=col, outline=(15, 15, 18), width=4)

def blast(can, cx, cy, age, sc=1.0):
    """explosión procedural: bola de fuego deformable, chispas balísticas, humo que sube."""
    if age < 0 or age > 5: return can
    fx = Image.new('RGBA', can.size); d = ImageDraw.Draw(fx)
    for j in range(16):
        a_ = age - j * .1
        if a_ < 0: continue
        r = (20 + a_ * 22 + (j % 3) * 6) * sc; x = cx + a_ * 30 * sc + math.sin(j * 2.4 + a_) * a_ * 16 * sc; y = cy - (40 + a_ * 95 + j * 4) * sc
        al = int(max(0, 180 - a_ * 36))
        d.polygon([(x + math.cos(i * math.tau / 16) * r * (1 + .14 * math.sin(i * 3 + j + a_)), y + math.sin(i * math.tau / 16) * r * .85) for i in range(16)],
                  fill=(55 + j % 3 * 9, 58 + j % 3 * 9, 62 + j % 3 * 9, al))
    if age < 2.4:
        rad = (25 + 150 * (1 - math.exp(-age * 7))) * max(.08, 1 - age / 2.5) * sc
        for s_, col in [(1, (239, 69, 22, 245)), (.76, (255, 145, 25, 255)), (.48, (255, 220, 93, 255)), (.2, (255, 251, 210, 255))]:
            d.polygon([(cx + math.cos(i * math.tau / 48) * rad * s_ * (1 + .09 * math.sin(i * math.tau / 48 * 5 - age * 11)),
                        cy - 30 * sc - age * 20 * sc + math.sin(i * math.tau / 48) * rad * s_ * (1 + age * .16)) for i in range(48)], fill=col)
    if age < 1.5:
        for j in range(26):
            ang = j * 2.399; sp = (120 + (j % 9) * 40) * sc
            x = cx + math.cos(ang) * sp * age; y = cy - 30 * sc + math.sin(ang) * sp * age + 160 * age * age * sc
            d.line((x - math.cos(ang) * 18, y - math.sin(ang) * 18, x, y), fill=(255, 210, 80, int(255 * (1 - age / 1.5))), width=3)
    can = Image.alpha_composite(can.convert('RGBA'), fx).convert('RGB')
    if age < .12: can = Image.blend(can, Image.new('RGB', can.size, (255, 244, 215)), .45 * (1 - age / .12))
    return can

def shake(can, age, amp=16):
    if age < 0 or age > 1.2: return can
    a = amp * math.exp(-age * 3); dx = math.sin(age * 91) * a; dy = math.cos(age * 73) * a
    return can.transform(can.size, Image.Transform.AFFINE, (.98, 0, 19 + dx, 0, .98, 11 + dy), Image.Resampling.BILINEAR)

def scr(v, ll): return [v.P(*x) for x in ll]

def action(can, v, t, sid):
    p = PLANS[sid]; a, b = E.SC[sid]; u = t - a; dur = b - a
    phase = int(u / 7.5); q = min(1, max(0, (u % 7.5) / max(.5, min(7.5, dur - phase * 7.5)))); k = ease(q, 'inout')
    d = ImageDraw.Draw(can)
    # ríos y línea Maginot
    for name, rings in E.M.G['rivers'].items():
        for r in rings:
            if v.visible(r): d.line(scr(v, r), fill=(80, 140, 200), width=3 if v.wdeg > 10 else 5)
    if p.get('mag'):
        pts = scr(v, MAGINOT); kk = min(1, u / 1.4); n = max(2, int(len(pts) * kk) + 1)
        d.line(pts[:n], fill=(20, 20, 20), width=20); d.line(pts[:n], fill=(175, 180, 185), width=12)
        for x, y in pts[:n]: d.rectangle((x - 13, y - 10, x + 13, y + 10), fill=(120, 125, 130), outline=(20, 20, 20), width=3)
        x, y = pts[2]; txt(can, 'MAGINOT LINE', (x + 40, y + 60), 34, 'LBLUE')
    if p.get('demarc'):
        pts = scr(v, DEMARC)
        for j in range(len(pts) - 1):
            if j / (len(pts) - 1) < min(1, u / 1.5): d.line(pts[j:j + 2], fill=GOLD, width=7)
        txt(can, 'OCCUPIED ZONE', v.P(1.5, 48.6), 36, (255, 120, 110)); txt(can, 'VICHY FRANCE', v.P(2.5, 45.2), 36, 'LBLUE')
    if p.get('forest'):
        rnd = [(4.4 + (i * 0.37) % 2.4, 49.75 + (i * 0.23) % 0.65) for i in range(40)]
        for lo, la in rnd:
            x, y = v.P(lo, la); s_ = max(8, int(v.s * .06))
            d.polygon([(x, y - 2.2 * s_), (x - s_, y), (x + s_, y)], fill=(40, 105, 55), outline=(10, 30, 15))
    # etiquetas de lugares
    for j, name in enumerate(p['labels']):
        if name not in PLACES: continue
        x, y = v.P(*PLACES[name])
        if 60 < x < W - 60 and 50 < y < H * .82:
            r = 8 + 2 * math.sin(u * 3 + j); d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD, outline=(20, 30, 35), width=2)
            txt(can, name, (x, y + 38), 34)
    # rutas y tanques
    for j, (rn, col) in enumerate(p['routes']):
        route(d, scr(v, R[rn]), min(1, (u - j * .35) / 1.6), col)
    if p.get('cut'):
        x, y = v.P(1.6, 50.15); r = 30 + 10 * math.sin(u * 5); d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 230, 80), width=6)
    if p.get('tanks'):
        pts = scr(v, R[p['tanks']]); n = 4 if v.wdeg < 9 else 3; sz = (150 if v.wdeg < 9 else 120) * SCL
        if p.get('halt'): k = .55
        for j in range(n):
            kk = lerp(p.get('k0', .05), .92, k) - j * .1
            if kk < 0: continue
            (x, y), (dx, dy) = along(pts, kk)
            paste(can, p['tank'], sz, (x, y - 30 + 3 * math.sin(u * 14 + j)), t, a, flip=dx < 0, gesture=False)
    if p.get('halt'):
        x, y = v.P(2.9, 50.85); d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=(200, 30, 30), outline=(255, 255, 255), width=6)
        txt(can, 'HALT', (x, y), 30)
    if p.get('column'):
        pts = scr(v, R['SICKLE'][:3]); m = 9
        for j in range(m):
            kk = (j / m * .8 + u * .01) % .85
            (x, y), _ = along(pts, kk); paste(can, 'german_tank', 95 * SCL, (x, y - 18), t, a, flip=True, gesture=False)
    if p.get('ships') is True:
        pts = scr(v, R['DYNAMO'])
        for j, nm in enumerate(['destroyer', 'freighter', 'boat', 'destroyer', 'boat']):
            ph = (u * .09 + j / 5) % 1; back = ph > .5; kk = ph * 2 if not back else 2 - ph * 2
            (x, y), _ = along(pts, kk); y += (j - 2) * 38
            paste(can, nm, 190 if nm != 'boat' else 110, (x, y), t, a, flip=back, gesture=False)
        bx, by = v.P(2.45, 51.06)
        for j in range(9): paste(can, 'soldier', 62, (bx - 10 + j * 30, by - 8 + (j % 2) * 8), t, a, gesture=False)
    if p.get('refugees'):
        pts = scr(v, R['ROT1'][2:])
        for j in range(4):
            (x, y), _ = along(pts, (u * .05 + j * .2) % 1); paste(can, 'family', 170, (x, y - 40), t, a, gesture=False)
    if p.get('wreck'):
        x, y = v.P(2.6, 50.95)
        for j, nm in enumerate(['german_tank', 'french_tank', 'french_tank']):
            paste(can, nm, 140, (x + j * 120, y + (j % 2) * 30), t, a, rot=170 if j == 1 else 8, gesture=False)
        can = blast(can, x + 120, y - 10, (u % 4.5) * .9, .5)
    if p.get('fire'):
        x, y = v.P(*PLACES[p['fire']]); can = blast(can, x + 90 * SCL, y + 40, .45 + (u % 1.7), .6 * SCL)
    if p.get('fly') and p['fly'] in R:
        pts = scr(v, R[p['fly']]); (x, y), (dx, dy) = along(pts, k)
        paste(can, 'plane', 220 * SCL, (x, y - 40), t, a, flip=dx < 0, gesture=False, rot=-8 if p['fly'] == 'CRASH' and k > .8 else 0)
        if p['fly'] == 'CRASH' and k > .95: can = blast(can, pts[-1][0], pts[-1][1], (q - .95) * dur, .45)
    if p.get('bomb'):
        tx, ty = v.P(*PLACES[p['bomb']]); period = 2.6
        for j in range(2):
            ph = u - j * 1.3 + p.get('boff', 0)
            if ph < 0: continue
            age = ph % period; cyc = int(ph // period)
            ox = ((cyc * 97 + j * 53) % 160) - 80; oy = ((cyc * 61 + j * 31) % 70) - 35
            if age < .55:      # el avión baja en picada desde arriba a la izquierda
                kk = age / .55; px = lerp(tx + ox - 650, tx + ox + 60, kk); py = lerp(ty + oy - 520, ty + oy - 90, kk)
                paste(can, 'plane', 200 * SCL, (px, py), t, a, gesture=False, rot=-32)
                d = ImageDraw.Draw(can); d.line((px + 10, py + 20, lerp(px, tx + ox, .6), lerp(py, ty + oy, .6)), fill=(250, 250, 250), width=3)
            can = blast(can, tx + ox, ty + oy, age - .55, .8 * SCL)
            if 0 <= age - .55 < 1: can = shake(can, age - .55)
    if p.get('duel'):
        paste(can, 'french_tank', 640 if phase % 2 == 0 else 560, (lerp(-200, W * .27, min(1, u / .9)), H * .5 + 60), t, a, gesture=False)
        paste(can, 'german_tank', 520 if phase % 2 == 0 else 600, (lerp(W + 200, W * .73, min(1, u / .9)), H * .5 + 80 + (300 if VERT else 0)), t, a, flip=True, gesture=False)
        txt(can, 'FRANCE', (W * .27, H * .5 - 160), 46, 'LBLUE'); txt(can, 'GERMANY', (W * .73, H * .5 - 140 + (300 if VERT else 0)), 46, (255, 120, 110))
    if p.get('carriage'):
        x, y = W * (.5 if VERT else .61), H * .6; d = ImageDraw.Draw(can)
        d.rounded_rectangle((x - 330, y - 120, x + 330, y + 90), 26, fill=(120, 70, 40), outline=(15, 15, 15), width=8)
        for j in range(6): d.rectangle((x - 290 + j * 100, y - 90, x - 220 + j * 100, y - 30), fill=(255, 225, 140), outline=(15, 15, 15), width=5)
        for j in (-220, 220): d.ellipse((x + j - 45, y + 60, x + j + 45, y + 150), fill=(40, 40, 40), outline=(10, 10, 10), width=6)
        d.line((x - 420, y + 150, x + 420, y + 150), fill=(30, 30, 30), width=10)
        txt(can, '1918 = 1940', (x, y - 175), 44, 'GOLD')
    if p.get('empty'):
        x, y = W * (.5 if VERT else .68), H * .5; r = 150 + 6 * math.sin(u * 4); d = ImageDraw.Draw(can)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 90, 80), width=12); d.line((x - r * .7, y + r * .7, x + r * .7, y - r * .7), fill=(255, 90, 80), width=12)
        txt(can, 'RESERVE', (x, y + r + 50), 44)
    # personajes (sobre el mapa, en el tercio inferior)
    chars = p.get('chars') or []; names = p.get('names') or []
    for j, c in enumerate(chars[:2]):
        side = (j == 0 and len(chars) > 1) or (len(chars) == 1 and p['variant'] % 2)
        x = W * (.27 if VERT else .17) if side else W * (.73 if VERT else .83); ent = min(1, u / .7); x += (-1 if side else 1) * 320 * (1 - ease(ent)); cy = H * (.6 if VERT else .565)
        size = (360 if VERT else 430) if c not in ('pow', 'hands_up') else 380
        paste(can, c, size, (x, cy), t, a, flip=not side)
        if j < len(names): txt(can, names[j], (x, cy + size * .58), 34, 'GOLD')
    if p.get('prop'): paste(can, p['prop'], 170, (W / 2 + 60 * math.sin(u), H * .52 - 40 * math.sin(q * math.pi)), t, a + .3)
    if p.get('phone') or p.get('wires') or p.get('radio'):
        d = ImageDraw.Draw(can); x0, x1 = (W * .25, W * .75); y0 = H * .435
        for j in range(12):
            if (j / 12) < min(1, u / 1.5):
                xx = lerp(x0, x1, j / 12); yy = y0 - 50 * math.sin(j / 11 * math.pi)
                if p.get('wires') and j > 5 + int(u * 2) % 6: break
                d.line((xx, yy, lerp(x0, x1, (j + .6) / 12), y0 - 50 * math.sin((j + .6) / 11 * math.pi)), fill=(245, 200, 90), width=6)
        if p.get('radio'):
            for j in range(3):
                r = (u * 120 + j * 60) % 180; d.arc((W * .83 - r, H * .39 - r, W * .83 + r, H * .39 + r), 200, 340, fill=(140, 220, 255), width=5)
    return can

for sid in E.ORDER:
    p = plan(sid); PLANS[sid] = p
    fills = FILL['all'] if p['fill'] == 'all' else [('COUNTRIES:France,Belgium,Netherlands,Luxembourg,Germany,Poland,Austria,Czechia,Denmark', (220, 50, 40), .2)]
    v0 = VIEWS[p['view']]; o = [(0, 0, 1), (.04, -.02, .86), (-.04, .015, 1.08), (.02, .025, .93)][p['variant']]
    vv = View(v0.lon + o[0] * v0.wdeg, v0.lat + o[1] * v0.wdeg, v0.wdeg * o[2]) if sid != '001' else v0
    E.STORY[sid] = {'view': vv, 'fill': [(f[0], f[1], f[2], None) for f in fills], 'custom2': [], 'fx': []}
    if p.get('bomb'):
        a, b = E.SC[sid]
        for j in range(2):
            tt = .55 + j * 1.3
            while tt < b - a: E.SFX.append({'t': round(a + tt, 3), 'type': 'boom', 'vol': .22}); tt += 2.6
    if p.get('routes') or p.get('tanks'): E.STORY[sid]['fx'] = [(0, 'whoosh', .06)]

# action devuelve una imagen nueva (explosiones): envolver render_scene
base_render_scene = E.render_scene
def moving_scene(sid, t):
    can = base_render_scene(sid, t); p = PLANS[sid]; v = E.scene_view(E.STORY[sid], sid, t)
    can = action(can, v, t, sid)
    a, b = E.SC[sid]; u = t - a
    if p.get('duel') or p.get('carriage') or p.get('empty'): return can
    cx, cy = W / 2, H * .48
    for name in p['labels']:
        x, y = v.P(*PLACES[name])
        if 200 < x < W - 200 and 150 < y < H * .74: cx, cy = x, y; break
    z = 1 + .09 * (.5 - .5 * math.cos(u * math.tau / 7)); inv = 1 / z
    return can.transform(can.size, Image.Transform.AFFINE, (inv, 0, cx * (1 - inv), 0, inv, cy * (1 - inv)), Image.Resampling.BILINEAR)
E.render_scene = moving_scene
# primera escena: el avión ya cae en picada desde el cuadro 0 y la bomba estalla a 0.25 s
PLANS['001'].update(bomb='SEDAN', fly='DIVE', view='sedan', boff=.3); E.STORY['001']['view'] = VIEWS['sedan']
E.SFX.extend([{'t': 0, 'type': 'boom', 'vol': .3}])
