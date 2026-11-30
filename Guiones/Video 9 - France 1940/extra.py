"""Inserta frases nuevas sin renumerar las escenas ya grabadas (ids x01, x02...) y graba solo esas."""
import json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent
ADD = {
 "It begins with a wall, a forest, and a plan that almost nobody expected.": [
  "To see how it happened, we have to follow the campaign day by day, and look at the decisions made on both sides."],
 "That belief would turn out to be the most expensive mistake of the campaign.": [
  "The Ardennes was not empty, and it was not completely unguarded.",
  "But the French troops placed behind it were among the weakest in the army, because commanders thought the forest itself would do most of the work."],
 "Many French tanks had no radios at all.": [
  "A tank commander who saw an opportunity often had no quick way to tell anyone else about it.",
  "Orders could take hours to travel from headquarters to the front."],
 "The real knife would come through the forest.": [
  "It was a dangerous gamble.",
  "If the Allies spotted the tanks in the narrow forest roads, the German armour could be trapped and destroyed before it ever reached open country.",
  "Several German generals thought the plan was reckless."],
 "Within about a day, the fort had fallen.": [
  "The Netherlands held out for only five days.",
  "After the German bombing of Rotterdam on the fourteenth of May, the Dutch army surrendered."],
 "Further north, at Dinant, troops under Erwin Rommel had also forced a crossing.": [
  "Rommel's division moved so fast, and so far ahead of its own reports, that it became known as the ghost division."],
 "Gamelin's answer was one word: aucune.": [],
 "But it was a local blow, and it could not close the corridor.": [
  "Weygand tried to organise a counterattack from north and south to cut through the German corridor.",
  "But the armies needed for it were exhausted, short of supplies, and could barely talk to each other."],
 "Smaller civilian boats, later called the little ships, helped carry men from the beaches to larger vessels.": [
  "Soldiers waited for hours in long lines on the open sand, under attack from German aircraft.",
  "Others walked out along the long breakwater at Dunkirk harbour, where most of the men were actually taken off.",
  "Above the beaches, the Royal Air Force fought to keep the German bombers away, although many soldiers on the ground never saw them."],
 "Millions of civilians had already fled south, filling the roads with cars, carts and people on foot.": [
  "Their flight blocked the roads that the army needed, and German aircraft sometimes attacked the columns."],
 "Around one point eight million French soldiers became prisoners of war.": [
  "Most of them would spend the next five years in camps in Germany.",
  "For many French people, the shock of 1940 was even greater than the occupation itself.",
  "The country that had held for four years in the First World War had collapsed in six weeks."],
 "The difference was in how those forces were used.": [
  "Many French soldiers fought bravely, and some units inflicted heavy losses on the Germans.",
  "The defeat was not a story of cowardice, but of a system that could not react in time."],
}
g = json.loads((P / 'guion.json').read_text(encoding='utf-8'))
if any(s['id'].startswith('x') for s in g['scenes']): sys.exit('ya aplicado')
out = []; new = []; n = 0
for s in g['scenes']:
    out.append(s)
    for line in ADD.get(s['text'], []):
        n += 1; x = dict(s, id=f'x{n:02}', text=line); out.append(x); new.append(x)
missing = [k for k in ADD if ADD[k] and not any(s['text'] == k for s in g['scenes'])]
assert not missing, missing
g['scenes'] = out
(P / '_prep' / 'guion_extra.json').write_text(json.dumps(dict(g, scenes=new), ensure_ascii=False), encoding='utf-8')
subprocess.run([sys.executable, str(P.parents[1] / 'Scripts' / 'voz.py'), str(P / '_prep' / 'guion_extra.json'), str(P / 'audio'), '+4%'], check=True)
(P / 'guion.json').write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(new), 'nuevas;', sum(len(s['text'].split()) for s in out), 'palabras')
