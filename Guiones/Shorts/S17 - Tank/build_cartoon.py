"""S17 en estilo ilustración plana (como el viral de la cerda): fondos + tanque-personaje de Codex, animados aquí.
python build_cartoon.py [--frame t ...]   ->  Render/Shorts/S17_Tank.mp4"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'cartoon')
W, H, FPS = 1080, 1920, 30
TL = json.load(open(os.path.join(HERE, 'timeline.json'), encoding='utf-8'))
SC = {x['id']: (x['start'], x['start'] + x['dur']) for x in TL['timeline']}; TOTAL = TL['total'] + 1.2
FB = r'C:\Windows\Fonts\ariblk.ttf'
FONTS = {}
def font(s):
    if s not in FONTS: FONTS[s] = ImageFont.truetype(FB, s)
    return FONTS[s]
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def back(x):  # entrada con rebote
    x = max(0, min(1, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def bg(name):
    im = Image.open(os.path.join(C, name)).convert('RGB'); s = max(W * 1.12 / im.width, H * 1.12 / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
def sprite(name):
    im = Image.open(os.path.join(C, name)).convert('RGBA')
    # quitar el blanco del borde por relleno desde las esquinas (los ojos blancos quedan)
    m = Image.new('L', im.size, 0); rgb = im.convert('RGB')
    for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        ImageDraw.floodfill(rgb, c, (255, 0, 255), thresh=40)
    px = rgb.load(); al = Image.new('L', im.size, 255); pa = al.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == (255, 0, 255): pa[x, y] = 0
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(al); return im.crop(im.getbbox())
B = {n: bg(f'bg_{n}.png') for n in ['mud', 'factory', 'inside', 'mask', 'cambrai']}
S = {n: sprite(f'tank_{n}.png') for n in ['male', 'female', 'tarp']}
SCACHE = {}
def spr(n, w, rot=0, flip=False):
    k = (n, int(w) // 6, int(rot), flip)
    if k not in SCACHE:
        if len(SCACHE) > 200: SCACHE.clear()
        im = S[n]; h = int(im.height * w / im.width); im = im.resize((int(w), h), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
        SCACHE[k] = im
    return SCACHE[k]
def put(can, im, cx, cy): can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def tag(can, s, x, y, age, point=None, size=58):
    """etiqueta amarilla con borde negro (como 'TRUFA' en el viral); aparece con rebote."""
    if age < 0: return
    k = back(age / .35); f = font(int(size * max(.05, k)))
    d = ImageDraw.Draw(can); b = d.textbbox((0, 0), s, font=f); tw, th = b[2] - b[0], b[3] - b[1]; pad = 22 * k
    box = (x - tw / 2 - pad, y - th / 2 - pad * .8, x + tw / 2 + pad, y + th / 2 + pad * .8)
    if point and k > .6:
        d.line((x, y, point[0], point[1]), fill=(20, 20, 20), width=9); d.ellipse((point[0] - 12, point[1] - 12, point[0] + 12, point[1] + 12), fill=(255, 210, 40), outline=(20, 20, 20), width=5)
    d.rounded_rectangle((box[0] + 7, box[1] + 9, box[2] + 7, box[3] + 9), 18, fill=(20, 20, 20))
    d.rounded_rectangle(box, 18, fill=(255, 210, 40), outline=(20, 20, 20), width=7)
    d.text((x - tw / 2 - b[0], y - th / 2 - b[1]), s, font=f, fill=(20, 20, 20))

def puff(can, x, y, age, sc=1.0):
    """explosión plana: círculos naranja/amarillo y humo gris que sube."""
    if age < 0 or age > 2.2: return
    d = ImageDraw.Draw(can)
    for j in range(7):
        a = age - j * .04; ang = j * 2.4; r = (60 + 40 * (j % 3)) * sc * min(1, a * 5) * max(0, 1 - a / 2.2)
        cx, cy = x + math.cos(ang) * 70 * sc * a, y - 120 * sc * a + math.sin(ang) * 40 * sc
        if r > 2: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 116, 112, 255), outline=(40, 40, 40), width=5)
    if age < .7:
        r = 190 * sc * math.sin(age / .7 * math.pi) + 10
        for s_, col in [(1, (240, 90, 30)), (.7, (255, 170, 40)), (.4, (255, 235, 140))]:
            pts = [(x + math.cos(i * math.tau / 14) * r * s_ * (1.25 if i % 2 else .8), y + math.sin(i * math.tau / 14) * r * s_ * (1.25 if i % 2 else .8)) for i in range(14)]
            d.polygon(pts, fill=col, outline=(40, 30, 20), width=5)

def flash(can, x, y, r):
    d = ImageDraw.Draw(can)
    for s_, col in [(1, (255, 150, 30)), (.55, (255, 240, 150))]:
        d.polygon([(x + math.cos(i * math.tau / 10) * r * s_ * (1.5 if i % 2 else .6), y + math.sin(i * math.tau / 10) * r * s_ * (1.5 if i % 2 else .6)) for i in range(10)], fill=col, outline=(40, 30, 20), width=4)

def heat(can, u):
    d = ImageDraw.Draw(can)
    for j in range(7):
        x = 120 + j * 140; ph = u * 3 + j
        d.line([(x + 16 * math.sin(ph + k * .9), 700 - k * 34 - (u * 70 % 70)) for k in range(8)], fill=(255, 120, 60), width=9)

def camera(im, u, zoom=(1.0, 1.06), pan=(0, 0), shake_age=-1):
    z = zoom[0] + (zoom[1] - zoom[0]) * ease(u / 6)
    cw, ch = W / z, H / z; cx = im.width / 2 + pan[0] * ease(u / 6); cy = im.height / 2 + pan[1] * ease(u / 6)
    if 0 <= shake_age < .8: a = 26 * math.exp(-shake_age * 4); cx += math.sin(shake_age * 80) * a; cy += math.cos(shake_age * 67) * a
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.crop(tuple(int(v) for v in box)).resize((W, H), Image.BILINEAR).convert('RGBA')

GY = H * .53  # suelo donde rueda el tanque
def scene(sid, u, dur):
    """dibuja la escena sid en el instante u (segundos desde su inicio)."""
    bob = 6 * math.sin(u * 13)
    if sid == '001':
        can = camera(B['mud'], u, (1.08, 1.0), shake_age=u)
        puff(can, 760, GY - 60, u + .25, 1.3)
        x = 170 + 390 * ease(u / 2.2); put(can, spr('male', 760), x, GY + bob)
        puff(can, 330, GY + 40, u - 2.6, .9)
        tag(can, '28 TONS', 540, 430, u - 1.4, point=(x + 40, GY - 120))
        tag(can, 'MUD', 300, 1300, u - 3.2, point=(380, 1150), size=50)
    elif sid in ('002', '003', '004'):
        can = camera(B['factory'], u, (1.0, 1.05))
        if sid == '002':
            put(can, spr('male', 720), W / 2, GY + bob)
            tag(can, 'LINCOLN', 540, 380, u - .3); tag(can, '1915', 820, 1250, u - 1.4, size=50)
        elif sid == '003':
            put(can, spr('tarp', 760), W / 2, GY + bob)
            tag(can, 'TOP SECRET', 540, 380, u - 1.0)
        else:
            put(can, spr('male', 720), W / 2, GY + bob)
            if u < 1.2: put(can, spr('tarp', 760, rot=int(-25 * ease(u / 1.2))), W / 2 + 300 * ease(u / 1.2), GY - 900 * ease(u / 1.2) ** 2)
            tag(can, '"TANK"', 540, 380, u - .5, point=(W / 2, GY - 150), size=72)
    elif sid == '005':
        can = camera(B['mud'], u, (1.0, 1.04), pan=(60, 0))
        x = 160 + 760 * u / dur; put(can, spr('male', 700), x, GY + bob)
        tag(can, '6 KM/H', 540, 400, u - 2.4, point=(x, GY - 130))
        tag(can, 'SOMME 1916', 540, 1300, u - .4, size=48)
    elif sid == '006':
        can = camera(B['inside'], u, (1.0, 1.1)); heat(can, u)
        tag(can, '50°C', 820, 380, u - 2.0, size=72); tag(can, '8 MEN', 260, 1300, u - .8, size=54)
    elif sid == '007':
        can = camera(B['mask'], u, (1.0, 1.08))
        for j in range(4):
            ph = (u * 2.4 + j * .27) % 1
            if ph < .25: flash(can, 220 + j * 210, 520 + (j % 2) * 260, 46 * (1 - ph * 3))
        tag(can, 'HOT METAL', 300, 360, u - .6, size=52); tag(can, 'CHAINMAIL MASK', 540, 1320, u - 2.6, size=50)
    elif sid in ('008', '009'):
        can = camera(B['mud'], u, (1.0, 1.03))
        e = ease(u / .5) if sid == '008' else 1
        xm, xf = W * .5 - (1 - e) * 900, W * .5 + (1 - e) * 900
        m, f = spr('male', 640), spr('female', 640)
        ym, yf = H * .33 + bob, H * .62 + bob
        put(can, m, xm, ym); put(can, f, xf, yf)
        if sid == '008': tag(can, 'MALE', 220, ym - 260, u - .3, size=54); tag(can, 'FEMALE', 860, yf - 260, u - .6, size=54)
        else:
            if u % 1.3 < .25: flash(can, xm + m.width * .3, ym + m.height * .06, 90 * (1 - (u % 1.3) * 4))
            if (u * 8) % 1 < .5: flash(can, xf + f.width * .26, yf - f.height * .02, 34); flash(can, xf + f.width * .26, yf + f.height * .1, 30)
            tag(can, 'CANNON', 230, ym - 260, u - .3, size=54); tag(can, 'MACHINE GUNS', 700, yf - 260, u - 1.6, size=50)
    elif sid == '010':
        can = camera(B['cambrai'], u, (1.12, 1.0), shake_age=(u % 1.9))
        for j in range(3): puff(can, 200 + j * 330, 560 + (j % 2) * 120, (u - j * .6) % 1.9, .7)
        tag(can, 'CAMBRAI 1917', 540, 360, u - .5); tag(can, '~400 TANKS', 540, 1320, u - 2.0, size=54)
    else:  # 011, 012
        can = camera(B['mud'], u, (1.0, 1.05))
        sz = 780 * (1 + .04 * math.sin(u * 6)); put(can, spr('male', sz), W / 2, GY + bob)
        if sid == '011':
            d = ImageDraw.Draw(can)
            for j in range(6):
                a = u * 1.5 + j; x, y = W / 2 + math.cos(a) * 430, GY - 60 + math.sin(a) * 300; r = 26 + 8 * math.sin(u * 6 + j)
                d.polygon([(x + math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45), y + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else .45)) for i in range(10)], fill=(255, 215, 50), outline=(30, 30, 30), width=4)
            tag(can, 'COMPLIMENT', 540, 400, u - 1.6, size=66)
        else:
            tag(can, 'TAG THEM', 540, 400, u - 1.3, size=72)
    return can

WORDS = TL['words']
def captions(can, t):
    g, cur = [], []
    for w in WORDS:
        if cur and (len(cur) >= 3 or cur[0]['scene'] != w['scene']): g.append(cur); cur = []
        cur.append(w)
    g.append(cur)
    for grp in g:
        if grp[0]['s'] - .05 <= t < max(grp[-1]['e'], grp[0]['s'] + .65):
            s = ' '.join(x['w'] for x in grp); age = t - grp[0]['s']; f = font(int(70 * (.85 + .15 * back(age / .2))))
            d = ImageDraw.Draw(can); b = d.textbbox((0, 0), s, font=f, stroke_width=9)
            d.text((W / 2 - (b[2] - b[0]) / 2, H * .80 - (b[3] - b[1]) / 2), s, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=(15, 15, 15))
            break

ORDER = [x['id'] for x in TL['timeline']]
def frame(t):
    sid = ORDER[-1]
    for s in ORDER:
        if SC[s][0] <= t < SC[s][1]: sid = s; break
    a, b = SC[sid]; can = scene(sid, t - a, b - a); captions(can, t)
    if t - a < .12 and sid != '001':  # corte con destello corto
        can = Image.blend(can, Image.new('RGBA', can.size, (255, 255, 255, 255)), .35 * (1 - (t - a) / .12))
    return can.convert('RGB')

if __name__ == '__main__':
    a = sys.argv
    if '--frame' in a:
        for v in a[a.index('--frame') + 1:]: frame(float(v)).save(os.path.join(C, f'test_{float(v):05.1f}.jpg'), quality=85)
        sys.exit()
    ev = [{'t': 0, 'type': 'boom', 'vol': .35}, {'t': SC['001'][0] + 2.6, 'type': 'boom', 'vol': .25}]
    for s in ORDER: ev.append({'t': round(SC[s][0], 3), 'type': 'whoosh', 'vol': .08})
    for s, dt, ty in [('004', 0, 'whoosh'), ('006', 0, 'fire'), ('007', .2, 'mg'), ('009', 0, 'boom'), ('010', 0, 'boom'), ('010', 1.9, 'boom'), ('011', 1.6, 'pop'), ('012', 1.3, 'pop'), ('005', 0, 'creak'), ('001', .4, 'creak')]:
        ev.append({'t': round(SC[s][0] + dt, 3), 'type': ty, 'vol': .2, 'd': 3})
    json.dump({'music': True, 'bpm': 96, 'music_vol': 0.09, 'whoosh_cuts': False, 'events': ev}, open(os.path.join(HERE, 'sfx.json'), 'w'), indent=1)
    if os.path.exists(os.path.join(HERE, 'sfx.wav')): os.remove(os.path.join(HERE, 'sfx.wav'))
    subprocess.run([sys.executable, os.path.join(HERE, 'short_sfx_v8.py'), HERE], check=True)
    out = os.path.join(HERE, '..', '..', '..', 'Render', 'Shorts', 'S17_Tank.mp4'); vid = os.path.join(HERE, '_cartoon_video.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print(i, '/', n, flush=True)
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', os.path.join(HERE, 'voz.wav'), '-i', os.path.join(HERE, 'sfx.wav'), '-filter_complex',
                    '[1:a]apad[v];[v][2:a]amix=inputs=2:normalize=0:duration=longest,atrim=duration=%.3f,loudnorm=I=-14:TP=-1.5:LRA=11[a]' % TOTAL,
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', '%.3f' % TOTAL, out], check=True)
    print('listo', out)
