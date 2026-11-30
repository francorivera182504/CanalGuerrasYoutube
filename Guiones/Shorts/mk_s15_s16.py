import json, os
B = os.path.dirname(os.path.abspath(__file__))
S = {
 'S15 - Ardennes': ("The Forest France Thought No Army Could Cross", [
  "German tanks burst out of a forest France thought no army could cross.",
  "In 1940, France had the Maginot Line, a wall of forts along the German border.",
  "But north of it lay the Ardennes: hills, narrow roads and thick forest.",
  "French generals believed a modern army would need weeks to get through.",
  "So they sent their best troops north, into Belgium.",
  "Germany did the opposite.",
  "Columns of tanks squeezed through the forest in a giant traffic jam.",
  "Allied planes barely touched it.",
  "In three days, they reached the River Meuse at Sedan.",
  "One week later, they were at the English Channel.",
  "The best French armies were trapped in the north, and France fell in six weeks.",
  "Was the forest a French mistake, or a German gamble that just worked?"]),
 'S16 - Aucune': ("The One Word That Told Churchill France Was Lost", [
  "Churchill asked one question in Paris, and the answer was a single word.",
  "It was May the sixteenth, 1940.",
  "Three days earlier, German tanks had smashed through the French line at Sedan.",
  "Now they were racing west across France.",
  "Churchill flew to Paris to meet the French commander, General Gamelin.",
  "He asked: where is the strategic reserve?",
  "The force kept back to plug exactly this kind of gap.",
  "Gamelin shrugged and said: aucune. None.",
  "Outside, officials were burning secret files in the garden.",
  "Four days later, German tanks reached the sea.",
  "Six weeks after the attack began, France signed an armistice.",
  "Could anything have saved France at that point?"]),
}
for folder, (title, lines) in S.items():
    d = os.path.join(B, folder); os.makedirs(d, exist_ok=True)
    g = dict(title=title, voice='en-GB-RyanNeural', scenes=[dict(id=f'{i+1:03}', chapter='S. SHORT', style='MAP', headline='', text=l) for i, l in enumerate(lines)])
    json.dump(g, open(os.path.join(d, 'guion.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(folder, sum(len(l.split()) for l in lines), 'palabras')
