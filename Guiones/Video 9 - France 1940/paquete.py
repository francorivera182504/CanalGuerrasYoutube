"""Paquete de subida (V9 + S15 + S16) y SRT del largo. Escrito por Claude (Codex sin tokens)."""
import json
from pathlib import Path
P = Path(__file__).resolve().parent; S = P.parent / 'Shorts'
TL = json.loads((P / 'timeline.json').read_text(encoding='utf-8')); G = json.loads((P / 'guion.json').read_text(encoding='utf-8'))
st = {x['id']: x['start'] for x in TL['timeline']}
def mmss(t): t = int(t); return f'{t // 60}:{t % 60:02d}'
caps, seen = [], set()
for s in G['scenes']:
    if s['chapter'] not in seen:
        seen.add(s['chapter']); caps.append(f"{mmss(st[s['id']])} {s['chapter'].split('. ', 1)[1].title()}")
caps[0] = '0:00 ' + caps[0].split(' ', 1)[1]
# SRT por frases cortas
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s_ = t % 60; return f'{h:02d}:{m:02d}:{int(s_):02d},{int(s_ % 1 * 1000):03d}'
lines, cur = [], []
for w in TL['words']:
    if cur and (len(cur) >= 7 or cur[0]['scene'] != w['scene']): lines.append(cur); cur = []
    cur.append(w)
lines.append(cur)
(P / 'Video9_France.srt').write_text(''.join(f"{i+1}\n{ts(l[0]['s'])} --> {ts(l[-1]['e'] + .1)}\n{' '.join(x['w'] for x in l)}\n\n" for i, l in enumerate(lines)), encoding='utf-8')
TAGS_L = 'fall of france, fall of france 1940, battle of france, how france fell, ww2, world war 2, blitzkrieg, ardennes, sedan 1940, maginot line, dunkirk, operation dynamo, manstein plan, sickle cut, guderian, rommel, churchill, de gaulle, ww2 history, ww2 documentary, animated history, history explained, why france lost'
DESC_L = f"""In May 1940, France had one of the largest armies in the world, more tanks than Germany and a powerful ally in Britain. Six weeks later it had signed an armistice. How did it happen?

This animated history follows the campaign step by step: the Maginot Line, the Manstein plan through the Ardennes, the crossing of the Meuse at Sedan, the race to the Channel, the evacuation from Dunkirk and the armistice at Compiègne, and asks why France really fell.

Chapters
""" + '\n'.join(caps) + """

Animated reconstruction. Maps based on Natural Earth. Figures are rounded; numbers for the campaign vary between sources.

#ww2 #history #fallofFrance"""
PIN_L = "Was France beaten by a better army, or by a better plan and its own mistakes? What do you think?"
out = f"""# Paquete de subida — Video 9 (Claude, Codex sin tokens)

## TITLE
How France Fell in Six Weeks (1940)
Alternativas: "Why France Collapsed in 1940" / "The Forest That Broke France: 1940 Explained"

## DESCRIPTION
{DESC_L}

## TAGS
{TAGS_L}

## PINNED COMMENT
{PIN_L}

## SETTINGS
No es para niños · Contenido alterado: No · Inglés (Reino Unido) · Educación · Subtítulos: Video9_France.srt
Miniaturas para Test & Compare: Miniatura/France1940/01_6WEEKS.png, 02_FOREST.png, 03_AUCUNE.png

## NOTAS
Revisar a las 24 h el CTR y a las 48 h la retención en 0:00–1:00 (hook con bombardeo en Sedan).
"""
(P / 'Paquete de subida (Claude).md').write_text(out, encoding='utf-8')
SH = {
 'S15 - Ardennes': ("Why France Ignored This Forest", "The forest France thought no army could cross, and the German gamble that went straight through it in 1940. #ww2 #history #shorts",
                    'ww2, fall of france, ardennes, blitzkrieg, 1940, maginot line, sedan, ww2 history, history shorts, animated history, battle of france',
                    "Was the Ardennes a French mistake or a German gamble that just worked?"),
 'S16 - Aucune': ("The One Word That Told Churchill France Was Lost", "May 16, 1940: Churchill asks where the French reserve is. The answer is one word. #ww2 #churchill #shorts",
                  'ww2, churchill, fall of france, 1940, gamelin, battle of france, blitzkrieg, ww2 history, history shorts, animated history',
                  "Could anything have saved France after Sedan? What would you have done?"),
}
for f, (t, d, tg, pin) in SH.items():
    (S / f / 'Paquete de subida (Claude).md').write_text(f"""# Paquete de subida — {f} (Claude)

## TITLE
{t}

## DESCRIPTION
{d}

## TAGS
{tg}

## RELATED VIDEO
How France Fell in Six Weeks (1940) — el largo del Video 9 (cuando esté público)

## PINNED COMMENT
{pin}

## SETTINGS
No es para niños · Contenido alterado: No · Inglés (Reino Unido) · Educación
""", encoding='utf-8')
print('\n'.join(caps))
