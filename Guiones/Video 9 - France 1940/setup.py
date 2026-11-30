"""Video 9 — Caída de Francia 1940. Prepara guion.json, motor (copiado del V8) y recortes de dibujos ya existentes del canal."""
import json, os, re, shutil, sys
from pathlib import Path
P = Path(__file__).resolve().parent; R = P.parents[1]; V8 = R / 'Guiones' / 'Video 8 - Libya'
(P / '_prep').mkdir(exist_ok=True); (P / 'assets').mkdir(exist_ok=True)

# guion: una línea = una escena
scenes = []; ch = ''
for line in (P / 'narrativa.txt').read_text(encoding='utf-8').splitlines():
    line = line.strip()
    if not line: continue
    if re.match(r'^[IVX]+\. ', line): ch = line; continue
    scenes.append(dict(id=f'{len(scenes)+1:03}', chapter=ch, style='MAP', headline='', text=line))
g = dict(title='How France Fell in Six Weeks', voice='en-GB-RyanNeural', scenes=scenes)
(P / 'guion.json').write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(scenes), 'escenas', sum(len(s['text'].split()) for s in scenes), 'palabras')

# motor
for f in ['engine.py', 'mapa.py', 'short_sfx_v8.py']:
    if not (P / f).exists(): shutil.copy2(V8 / f, P / f)
m = (P / 'mapa.py').read_text(encoding='utf-8')
m = m.replace('LON0, LON1, LAT0, LAT1 = -20.0, 80.0, -38.0, 48.0', 'LON0, LON1, LAT0, LAT1 = -16.0, 32.0, 34.0, 62.0')
m = m.replace('if n in ("Jordan", "Nile", "Euphrates", "Tigris"):', 'if n in ("Meuse", "Seine", "Somme", "Rhine", "Loire", "Aisne", "Dyle", "Maas", "Rhein", "Escaut", "Scheldt"):')
(P / 'mapa.py').write_text(m, encoding='utf-8')

# dibujos reutilizados (fondo blanco -> recorte)
A = {
 'german_tank': r"Guiones\Shorts\S07 - Hitler Fooled Europe\assets\german_tank.png",
 'french_tank': r"Guiones\Shorts\S07 - Hitler Fooled Europe\assets\french_tank.png",
 'hitler': r"Guiones\Shorts\S07 - Hitler Fooled Europe\assets\dictator_smug.png",
 'hitler_shock': r"Guiones\Shorts\S07 - Hitler Fooled Europe\assets\dictator_shock.png",
 'general': r"Imagenes\Video6\capas\el_general.png",
 'thinker': r"Guiones\Shorts\S04 - Saint-Nazaire\assets\general.png",
 'scout': r"Imagenes\Video5\capas\el_officer.png",
 'leader': r"Imagenes\Video5\capas\el_leader.png",
 'soldier_de': r"Guiones\Shorts\S13 - Krummlauf\assets\soldier_krumm.png",
 'soldier': r"Guiones\Shorts\S12 - Beyrle\assets\para.png",
 'pow': r"Guiones\Shorts\S12 - Beyrle\assets\pow.png",
 'hands_up': r"Guiones\Shorts\S12 - Beyrle\assets\hands_up.png",
 'plane': r"Guiones\Shorts\S08 - Howard\assets\fighter_de.png",
 'destroyer': r"Guiones\Shorts\S04 - Saint-Nazaire\assets\ship.png",
 'boat': r"Imagenes\Video6\capas\el_patrol_boat.png",
 'freighter': r"Guiones\Shorts\S06 - Dazzle\assets\ship_grey.png",
 'family': r"Imagenes\Video6\capas\el_family.png",
 'paper': r"Imagenes\Video5\capas\el_paper.png",
 'handshake': r"Imagenes\Video5\capas\el_handshake.png",
 'tommy': r"Guiones\Shorts\S04 - Saint-Nazaire\assets\commando.png",
 'sailor': r"Guiones\Shorts\S04 - Saint-Nazaire\assets\sailor.png",
}
sys.path.insert(0, str(P))
if '--assets' in sys.argv:
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage
    for k, p in A.items():
        im = Image.open(R / p).convert('RGBA'); a = np.asarray(im).copy()
        if a[..., 3].min() < 250:   # ya tiene alfa
            out = im
        else:
            white = (a[..., :3] >= 238).all(-1); lab, _ = ndimage.label(white)
            border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
            a[..., 3] = np.asarray(Image.fromarray(np.where(np.isin(lab, list(border)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)))
            out = Image.fromarray(a)
        out = out.crop(out.getbbox()); out.save(P / 'assets' / (k + '.png')); out.save(P / '_prep' / ('cut_el_' + k + '.png'))
    print('assets', len(A))
