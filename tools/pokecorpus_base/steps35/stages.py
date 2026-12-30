"""The number of stages of an evolution line, for trial_stages.py and its checks (see there for the choices).
STAGES: line -> 1, 2 or 3. count(species number, message, how): the number under which an entry counts; how = line (the main count), nobaby, path, then."""
import csv, collections
import runs as R
C = R.C; API = C.POKEAPI
rd = lambda fn: list(csv.DictReader(open(f'{API}/{fn}', encoding='utf-8')))
SP = {r['id']: r for r in rd('pokemon_species.csv')}
NAME = {r['pokemon_species_id']: r['name'] for r in rd('pokemon_species_names.csv') if r['local_language_id'] == '9'}
LAB = {1: 'one stage', 2: 'two stages', 3: 'three stages'}
UP = {i: r['evolves_from_species_id'] or None for i, r in SP.items()}; LINE = {i: 'line-' + r['evolution_chain_id'] for i, r in SP.items()}
KIDS = collections.defaultdict(list)
for i, p in UP.items():
    if p: KIDS[p].append(i)
MEMB = collections.defaultdict(list)
for i in SP: MEMB[LINE[i]].append(i)
def depth(i): return 1 + (depth(UP[i]) if UP[i] else 0)
def below(i, kids=KIDS): return 1 + max([below(k, kids) for k in kids[i]] or [0])
STAGES = {l: max(map(depth, m)) for l, m in MEMB.items()}
assert collections.Counter(STAGES.values()) == {1: 200, 2: 224, 3: 116}, collections.Counter(STAGES.values())
# ---- the pools ----
ULTRA = {*range(793, 800), *range(803, 807)}; PARADOX = {*range(984, 996), 1005, 1006, 1009, 1010, *range(1020, 1024)}      # as in groupings.py
line_of = lambda name: LINE[next(i for i, n in NAME.items() if n == name)]
ASIDE = {i for i in SP if int(i) in PARADOX or LINE[i] in {line_of('Cosmog'), line_of('Poipole'), line_of('Staryu')}}      # user, in the chat "Basal traits and heritability"
LEGEND = {i for i, r in SP.items() if r['is_legendary'] == '1' or r['is_mythical'] == '1' or int(i) in ULTRA}
POOL = {'all': set(SP), 'set aside': set(SP) - ASIDE, 'ordinary': set(SP) - ASIDE - LEGEND}
PARTNER = {line_of(n) for n in '''Bulbasaur Charmander Squirtle Chikorita Cyndaquil Totodile Treecko Torchic Mudkip Turtwig Chimchar Piplup Snivy Tepig Oshawott Chespin Fennekin Froakie Rowlet Litten Popplio
Grookey Scorbunny Sobble Sprigatito Fuecoco Quaxly'''.split()}      # the lines of the 27 first partner Pokémon, all of three stages
CHECKPOOL = {**POOL, 'no first partners': {i for i in POOL['ordinary'] if LINE[i] not in PARTNER}}      # the last one for the checks only
assert len(PARTNER) == 27 and {STAGES[l] for l in PARTNER} == {3}
# ---- variants ----
BABY = {i for i, r in SP.items() if r['is_baby'] == '1'}
NOBABY = {l: max(depth(i) - (1 if any(j in BABY for j in m) else 0) for i in m) for l, m in MEMB.items()}
# path: regional forms whose line has another length. The base species with its other form's evolution taken out; the entries of the form are told apart by message (REGIONAL below)
ONLY_FORM = {n: k for n, k in (("Farfetch’d", "Sirfetch’d"), ('Corsola', 'Cursola'), ('Qwilfish', 'Overqwil'), ('Basculin', 'Basculegion'), ('Linoone', 'Obstagoon'), ('Mr. Mime', 'Mr. Rime'))}
ID = {n: i for i, n in NAME.items()}
assert all(ID[k] and UP[ID[k]] == ID[n] for n, k in ONLY_FORM.items())
CUT = {ID[k] for k in ONLY_FORM.values()}; KID0 = {i: [k for k in v if k not in CUT] for i, v in KIDS.items()}; KID0 = collections.defaultdict(list, KID0)
REGIONAL = {}                      # message -> True for an entry of the regional form (filled by regional())
def path(i, form):
    """the longest path through a Pokémon: its depth plus what comes after it"""
    if i in CUT: return depth(i)
    form = form or NAME[i] == 'Mime Jr.'                # Mime Jr. has one form, which leads to both forms of Mr. Mime
    return depth(i) - 1 + below(i, KIDS if form else KID0)
GEN = {i: int(r['generation_id']) for i, r in SP.items()}
GAMEGEN = {}
for g, n in (('RedBlue Yellow Stadium', 1), ('GoldSilver Crystal Stadium2', 2), ('RubySapphire FireRedLeafGreen Emerald Colosseum XD Box', 3), ('DiamondPearl Platinum HeartGoldSoulSilver Ranch BattleRevolution', 4),
             ('BlackWhite Black2White2 DreamRadar', 5), ('XY OmegaRubyAlphaSapphire Bank', 6), ('SunMoon UltraSunUltraMoon LetsGoPikachuLetsGoEevee', 7), ('SwordShield BrilliantDiamondShiningPearl LegendsArceus', 8),
             ('ScarletViolet LegendsZA HOME Sleep TCGPocket Pokopia Champions UNITE', 9)):
    for x in g.split(): GAMEGEN[x] = n
def then(i, gen):
    """the length of the line when only the Pokémon of the generations up to gen existed"""
    m = [j for j in MEMB[LINE[i]] if GEN[j] <= gen or j == i]
    def d(j): return 1 + (d(UP[j]) if UP[j] in m else 0)
    return max(map(d, m))
def count(i, uid, how='line'):
    if how == 'line': return STAGES[LINE[i]]
    if how == 'nobaby': return NOBABY[LINE[i]]
    if how == 'path': return path(i, uid in regional())
    if how == 'then': return then(i, GAMEGEN[TAGS()[uid]['game']])
_T = {}
def TAGS():
    if not _T: _T.update({r['message']: r for r in csv.DictReader(open(C.p('steps35', 'pokedex_tags.tsv'), encoding='utf-8'), delimiter='\t')})
    return _T
def regional():
    """entries of the regional forms of the six Pokémon in ONLY_FORM: by type, and for Basculin (same type) by the message (form number 002 is the white-striped form)"""
    if not REGIONAL:
        ty = {'83': ('Fighting',), '222': ('Ghost',), '211': ('Dark', 'Poison'), '264': ('Dark', 'Normal'), '122': ('Ice', 'Psychic'), '263': ('Dark', 'Normal')}
        for uid, r in TAGS().items():
            i = r['national_number']; t = tuple(sorted(x for x in (r['type_1'], r['type_2']) if x))
            if ty.get(i) == t or (i == '550' and (uid.endswith('550_002') or uid == 'tcgp.Master.FLAVOR_1474')): REGIONAL[uid] = True
        assert REGIONAL
    return REGIONAL
