"""Trial, 12-30 (asked for by the user, 12-30: "Maybe it'd be a good idea to run our method on single stage, two stage and three stage lines to see if anything stands
out about them."; relayed from the chat "Basal traits and heritability"): the method on the Pokédex entries, with the evolution lines split by their number of stages.

A line (PokeAPI evolution chain) has as many stages as its longest path from the first Pokémon to the last. Counting choices, all Claude's, each tested by a variant below:
  - a baby Pokémon is a stage of its line (Pichu - Pikachu - Raichu: three; Bonsly - Sudowoodo: two);
  - a branched line counts once, by its longest branch (Eevee, Nincada: two; Applin: three, through Hydrapple);
  - all forms of a Pokémon are one line, so a line that is longer in one region has the longer length (Farfetch'd - Sirfetch'd: two; Zigzagoon - Linoone - Obstagoon: three);
  - a line has its present length in every game (Rhyhorn - Rhydon - Rhyperior: three, also in Red and Blue).

Comparisons (each a characteristic of groupings.py, whose code runs steps 4.2-4.4, 5.3 and 5.4):
  stages: one, two and three stages, each against all other lines; 1v2, 1v3, 2v3: two of the three groups against each other.
Pools:
  all; set aside: without the Pokémon the user has set aside in that thread (Paradox Pokémon, the lines of Cosmog, Poipole and Staryu);
  ordinary: also without Legendary and Mythical Pokémon and Ultra Beasts (as 2b in trial_mineral.py).
Variants of the counting choices, for stages in the pools all and ordinary:
  nobaby: a baby is no stage; path: every Pokémon and regional form by the longest path that runs through it (Farfetch'd of Kanto one, of Galar two; Flapple two, Hydrapple three);
  then: by the length the line had in the generation of the game that wrote the entry.
One Pokémon per line (single; Claude's check on the amount of text: a three-stage line has about five times the entries of a one-stage line): every line stands for its
  first Pokémon only (first), or for the Pokémon of its last stage only (last).
Output <BUILD>/stages/. Usage: trial_stages.py [variants | single]"""
import os, re, sys
MODE = sys.argv[1] if len(sys.argv) > 1 else ''; assert MODE in ('', 'variants', 'single')
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(HERE, 'groupings.py'), encoding='utf-8').read()
a, b = s.index('GROUPINGS = {'), s.index('# ---------------- mirror groups')
NEW = '''import stages as ST
def pick(pool, how='line', only=None, which=None):
    ok = ST.POOL[pool]
    def f(uid, u, s):
        i = species(s)
        if not i or i not in ok or which and ST.depth(i) != (1 if which == 'first' else ST.STAGES[ST.LINE[i]]): return None
        if how == 'then' and X not in ST.TAGS()[uid]['newly_written_in'].split(): return None        # a reprint counts with the game that first wrote it
        n = ST.count(i, uid, how)
        return (u, ST.LAB[n]) if n and (only is None or n in only) else None
    return f
GROUPINGS = {}
if MODE == '':
    for pool in ST.POOL:
        GROUPINGS[f'stages, {pool}'] = ('dex', pick(pool))
        for x, y in ((1, 2), (1, 3), (2, 3)): GROUPINGS[f'{x}v{y}, {pool}'] = ('dex', pick(pool, only=(x, y)))
elif MODE == 'variants':
    for pool in ('all', 'ordinary'):
        for how in ('nobaby', 'path', 'then'): GROUPINGS[f'stages {how}, {pool}'] = ('dex', pick(pool, how))
else:
    for pool in ('all', 'ordinary'):
        for which in ('first', 'last'):
            GROUPINGS[f'stages {which}, {pool}'] = ('dex', pick(pool, which=which))
            for x, y in ((1, 2), (1, 3), (2, 3)): GROUPINGS[f'{x}v{y} {which}, {pool}'] = ('dex', pick(pool, only=(x, y), which=which))
WOUT = C.p('stages', MODE) if MODE else C.p('stages'); os.makedirs(WOUT, exist_ok=True)
'''
s = s[:a] + f'MODE = {MODE!r}\n' + NEW + s[b:]
s = re.sub(r"os\.path\.join\(OUT, (f?'groupings|name\))", r'os.path.join(WOUT, \1', s)
assert s.count('os.path.join(WOUT') == 4, s.count('os.path.join(WOUT')
exec(compile(s, os.path.join(HERE, 'groupings.py'), 'exec'))
