"""S19 President: warm illustrated scenes, animated sprites, captions and subtle sound.
python build_cartoon.py [--frame t ...] -> Render/Shorts/S19_President.mp4"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'cartoon')
W, H, FPS = 1080, 1920, 30
TL = json.load(open(os.path.join(HERE, 'timeline.json'), encoding='utf-8'))
SC = {x['id']: (x['start'], x['start'] + x['dur']) for x in TL['timeline']}; LAST_WORD_END = max(w['e'] for w in TL['words']); TOTAL = math.floor((LAST_WORD_END + 1.2) * FPS) / FPS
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
    k = back(age / .35)
    if k < .22: return  # Avoid a one-frame black dash before the readable pop.
    f = font(int(size * max(.05, k)))
    d = ImageDraw.Draw(can); b = d.textbbox((0, 0), s, font=f); tw, th = b[2] - b[0], b[3] - b[1]; pad = 22 * k
    box = (x - tw / 2 - pad, y - th / 2 - pad * .8, x + tw / 2 + pad, y + th / 2 + pad * .8)
    if point and k > .6:
        d.line((x, y, point[0], point[1]), fill=(20, 20, 20), width=9); d.ellipse((point[0] - 12, point[1] - 12, point[0] + 12, point[1] + 12), fill=(255, 210, 40), outline=(20, 20, 20), width=5)
    d.rounded_rectangle((box[0] + 7, box[1] + 9, box[2] + 7, box[3] + 9), 18, fill=(20, 20, 20))
    d.rounded_rectangle(box, 18, fill=(255, 210, 40), outline=(20, 20, 20), width=7)
    d.text((x - tw / 2 - b[0], y - th / 2 - b[1]), s, font=f, fill=(20, 20, 20))

def puff(can, x, y, age, sc=1.0):
    """explosiÃ³n plana: cÃ­rculos naranja/amarillo y humo gris que sube."""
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

exec(open(os.path.join(HERE, 'scenes19.py'), encoding='utf-8').read())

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
            # Fit long three-word groups within the vertical safe width.
            while b[2] - b[0] > W - 100:
                f = font(f.size - 1); b = d.textbbox((0, 0), s, font=f, stroke_width=9)
            d.text((W / 2 - (b[2] - b[0]) / 2, H * .80 - (b[3] - b[1]) / 2), s, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=(15, 15, 15))
            break

ORDER = [x['id'] for x in TL['timeline']]
def frame(t):
    sid = ORDER[-1]
    for s in ORDER:
        if SC[s][0] <= t < SC[s][1]: sid = s; break
    a, b = SC[sid]; can = scene(sid, t - a, b - a); captions(can, t)
    return can.convert('RGB')

if __name__ == '__main__':
    a = sys.argv
    if '--frame' in a:
        for v in a[a.index('--frame') + 1:]: frame(float(v)).save(os.path.join(C, f'test_{float(v):05.1f}.jpg'), quality=85)
        sys.exit()
    ev = EVENTS(SC)
    json.dump({'total_duration': TOTAL, 'music': True, 'bpm': 96, 'music_vol': 0.09, 'whoosh_cuts': False, 'events': ev}, open(os.path.join(HERE, 'sfx.json'), 'w'), indent=1)
    if os.path.exists(os.path.join(HERE, 'sfx.wav')): os.remove(os.path.join(HERE, 'sfx.wav'))
    subprocess.run([sys.executable, os.path.join(HERE, 'short_sfx_v8.py'), HERE], check=True)
    out = os.path.join(HERE, '..', '..', '..', 'Render', 'Shorts', 'S19_President.mp4'); vid = os.path.join(HERE, '_cartoon_video.mp4')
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
