"""Trial, 12-30 (asked for by the user, 12-28): the method on the Pokédex entries of the 32 genderless Pokémon of the Mineral Egg Group
(PokeAPI: Mineral, gender unknown, and not Legendary, Mythical, Ultra Beast or Paradox), against
  mineral: the gendered Pokémon of the Mineral Egg Group;
  all: every other Pokémon;
  all but legendary: as all, without Legendary and Mythical Pokémon, Ultra Beasts and Paradox Pokémon (a check on all; Claude's addition).
Runs the code of groupings.py (steps 4.2-4.4, 5.3, 5.4) with these three characteristics in place of its own. Output <BUILD>/mineral/.
With the argument nopsychic (user, 12-30: "Yes please."): the same without the Pokémon that PokeAPI gives the Psychic type, on both sides; output <BUILD>/mineral_nopsychic/."""
import os, re, sys
NOPSY = 'nopsychic' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, 'groupings.py'), encoding='utf-8').read()
a, b = s.index('GROUPINGS = {'), s.index('# ---------------- mirror groups')
NEW = '''MIN = {i for i in GENDER if 'Mineral' in EGG[i]}; TARGET = {i for i in MIN if GENDER[i] == 'Gender unknown'}
assert len(TARGET) == 32 and len(MIN) == 85, (len(TARGET), len(MIN))
PSY = {r_['pokemon_id'] for r_ in csv.DictReader(open(f'{API}/pokemon_types.csv', encoding='utf-8')) if r_['type_id'] == '14'} if NOPSY else set()
def pick(pool): return lambda uid, u, s: (u, 'genderless' if species(s) in TARGET else 'others') if species(s) and species(s) not in PSY and (pool is None or species(s) in pool) else None
GROUPINGS = {'mineral': ('dex', pick(MIN)), 'all': ('dex', pick(None)), 'all but legendary': ('dex', pick(set(GENDER)))}
WOUT = C.p('mineral_nopsychic' if NOPSY else 'mineral'); os.makedirs(WOUT, exist_ok=True)
'''
s = s[:a] + f'NOPSY = {NOPSY}\n' + NEW + s[b:]
s = re.sub(r"os\.path\.join\(OUT, (f?'groupings|name\))", r'os.path.join(WOUT, \1', s)
assert s.count('os.path.join(WOUT') == 4, s.count('os.path.join(WOUT')
exec(compile(s, os.path.join(HERE, 'groupings.py'), 'exec'))
