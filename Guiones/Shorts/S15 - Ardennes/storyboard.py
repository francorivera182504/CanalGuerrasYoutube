"""S15 — el motor del Video 9 en vertical, con una puesta por frase."""
import os
_V9 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Video 9 - France 1940', 'storyboard.py')
exec(open(_V9, encoding='utf-8').read())
R['OVER'] = [(3.2, 50.9), (6.6, 49.4)]
VV = dict(sedan=View(4.95, 49.75, 1.9), east=View(6.4, 49.2, 3.4), ard=View(5.1, 49.95, 2.3), north=View(4.3, 50.4, 3.6),
          channel=View(2.8, 50.1, 4.2), france=View(3.0, 48.6, 7))
BASE = dict(routes=[], tanks=None, tank='german_tank', labels=[], chars=[], names=[], bomb=None, fly=None, fill='all', variant=0, boff=0)
P = {
 '001': dict(view='sedan', bomb='SEDAN', fly='DIVE', boff=.3, k0=.25, routes=[('SICKLE', RED)], tanks='SICKLE', forest=True, labels=['SEDAN']),
 '002': dict(view='east', mag=True, labels=['GERMANY', 'LUXEMBOURG']),
 '003': dict(view='ard', forest=True, labels=['ARDENNES', 'SEDAN']),
 '004': dict(view='ard', forest=True, labels=['ARDENNES'], chars=['general'], variant=1),
 '005': dict(view='north', routes=[('DYLE', BLUE), ('DYLE2', BLUE)], tanks='DYLE', tank='french_tank', labels=['BRUSSELS', 'BELGIUM']),
 '006': dict(view='north', routes=[('SICKLE', RED)], labels=['ARDENNES'], chars=['hitler'], names=['HITLER'], variant=1),
 '007': dict(view='ard', forest=True, column=True, labels=['ARDENNES']),
 '008': dict(view='ard', forest=True, column=True, fly='OVER', labels=['ARDENNES']),
 '009': dict(view='sedan', bomb='SEDAN', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['SEDAN', 'MEUSE']),
 '010': dict(view='channel', routes=[('SICKLE', RED)], tanks='SICKLE', labels=['ABBEVILLE', 'SEDAN']),
 '011': dict(view='france', routes=[('SICKLE', RED), ('DYLE', BLUE)], tanks='SICKLE', cut=True, labels=['PARIS', 'ABBEVILLE'], chars=['hands_up'], variant=1),
 '012': dict(view='ard', forest=True, routes=[('SICKLE', RED)], tanks='SICKLE', chars=['general', 'soldier_de'], labels=['SEDAN']),
}
for sid, upd in P.items():
    PLANS[sid] = dict(BASE, **upd); E.STORY[sid]['view'] = VV[upd['view']]
    E.STORY[sid]['fx'] = []
E.SFX[:] = [x for x in E.SFX if x.get('type') != 'boom']
for sid in E.ORDER:
    p = PLANS[sid]; a, b = E.SC[sid]
    if p.get('bomb'):
        for j in range(2):
            tt = .55 + j * 1.3 - p.get('boff', 0)
            while tt < b - a: E.SFX.append({'t': round(a + max(0, tt), 3), 'type': 'boom', 'vol': .3}); tt += 2.6
    if p.get('routes'): E.SFX.append({'t': round(a, 3), 'type': 'whoosh', 'vol': .1})
