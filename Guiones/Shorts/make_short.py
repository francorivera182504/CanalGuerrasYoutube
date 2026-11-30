"""Monta un Short vertical (1080x1920) con el motor del Video 9.
python make_short.py "S15 - Ardennes" S15_Ardennes   -> copia motor, ajusta formato y escribe build.py"""
import os, shutil, sys
from pathlib import Path
B = Path(__file__).resolve().parent; V9 = B.parent / 'Video 9 - France 1940'
d = B / sys.argv[1]; name = sys.argv[2]; (d / '_prep').mkdir(exist_ok=True)
for f in ['engine.py', 'mapa.py', 'short_sfx_v8.py']: shutil.copy2(V9 / f, d / f)
for f in os.listdir(V9 / '_prep'):
    if f.startswith('cut_el_') or f in ('base.png', 'geo.json'): shutil.copy2(V9 / '_prep' / f, d / '_prep' / f)
m = (d / 'mapa.py').read_text(encoding='utf-8'); m = m.replace('W, H = 1920, 1080', 'W, H = 1080, 1920'); (d / 'mapa.py').write_text(m, encoding='utf-8')
e = (d / 'engine.py').read_text(encoding='utf-8')
for a, b in [("if cur and (len(cur)>=5 or len(' '.join(x['w'] for x in cur))+len(w['w'])>38):", "if cur and (len(cur)>=3 or len(' '.join(x['w'] for x in cur))+len(w['w'])>17):"),
             ("put_text(can,' '.join(w['w'] for w in g),46,'WHITE',960,974,t,a,stroke=5,pop=False)", "put_text(can,' '.join(w['w'] for w in g),68,'WHITE',W/2,H*.74,t,a,stroke=8,pop=True)")]:
    assert a in e, a; e = e.replace(a, b)
(d / 'engine.py').write_text(e, encoding='utf-8')
b = (V9 / 'build.py').read_text(encoding='utf-8')
b = b.replace('os.path.join(ROOT, "Render", "Video9_France.mp4" if "--from" not in a else f"Video9_parte_{int(t0)}.mp4")', f'os.path.join(ROOT, "Render", "Shorts", "{name}.mp4")')
b = b.replace('"music_vol": 0.06', '"music_vol": 0.09').replace('nw = 6', 'nw = 4')
(d / 'build.py').write_text(b, encoding='utf-8')
print('ok', d)
