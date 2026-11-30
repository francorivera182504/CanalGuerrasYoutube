"""S16 — el motor del Video 9 en vertical, con una puesta por frase."""
import os
_V9 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Video 9 - France 1940', 'storyboard.py')
exec(open(_V9, encoding='utf-8').read())
VV = dict(sedan=View(4.95, 49.75, 1.9), paris=View(2.35, 48.9, 3.2), france=View(3.0, 48.6, 7), uk=View(1.0, 50.2, 5),
          channel=View(2.8, 50.1, 4.2), comp=View(2.6, 49.2, 3.2), hook=View(3.0, 49.6, 3.8))
BASE = dict(routes=[], tanks=None, tank='german_tank', labels=[], chars=[], names=[], bomb=None, fly=None, fill='all', variant=0, boff=0)
P = {
 '001': dict(view='hook', empty=True, fire='PARIS', routes=[('SICKLE', RED)], tanks='SICKLE', k0=.3, chars=['thinker', 'general'], names=['CHURCHILL', 'GAMELIN'], labels=['PARIS']),
 '002': dict(view='france', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['PARIS', 'SEDAN']),
 '003': dict(view='sedan', bomb='SEDAN', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'MEUSE']),
 '004': dict(view='channel', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'ABBEVILLE']),
 '005': dict(view='uk', fly='FLY', labels=['LONDON', 'PARIS'], chars=['general'], names=['GAMELIN'], variant=1),
 '006': dict(view='paris', labels=['PARIS'], chars=['thinker', 'general'], names=['CHURCHILL', 'GAMELIN']),
 '007': dict(view='france', routes=[('SICKLE', RED)], tanks='SICKLE', cut=True, labels=['PARIS', 'SEDAN']),
 '008': dict(view='paris', empty=True, labels=['PARIS'], chars=['general'], names=['GAMELIN']),
 '009': dict(view='paris', fire='PARIS', labels=['PARIS'], chars=['leader'], variant=1),
 '010': dict(view='channel', routes=[('SICKLE', RED)], tanks='SICKLE', cut=True, labels=['ABBEVILLE']),
 '011': dict(view='comp', carriage=True, labels=['COMPIEGNE']),
 '012': dict(view='france', routes=[('SICKLE', RED)], tanks='SICKLE', chars=['thinker', 'general'], labels=['PARIS']),
}
for sid, upd in P.items():
    PLANS[sid] = dict(BASE, **upd); E.STORY[sid]['view'] = VV[upd['view']]
    E.STORY[sid]['fx'] = []
E.SFX[:] = [x for x in E.SFX if x.get('type') != 'boom']
E.SFX.append({'t': 0, 'type': 'boom', 'vol': .3})
for sid in E.ORDER:
    p = PLANS[sid]; a, b = E.SC[sid]
    if p.get('bomb'):
        for j in range(2):
            tt = .55 + j * 1.3
            while tt < b - a: E.SFX.append({'t': round(a + tt, 3), 'type': 'boom', 'vol': .3}); tt += 2.6
    if p.get('routes'): E.SFX.append({'t': round(a, 3), 'type': 'whoosh', 'vol': .1})
