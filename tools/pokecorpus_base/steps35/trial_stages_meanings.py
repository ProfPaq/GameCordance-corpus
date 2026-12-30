"""The small differences of trial_stages_checks.py by meaning (12-30): how many lines of each group have a word of the meaning, in four languages, and whether the difference stays
when lines are compared only with lines of a similar kind. The word lists are Claude's, drawn up after the key words were known: the counts describe and do not test.
Controls (exact chance, lines compared within strata): text = five bands by amount of text; height, base stats = text bands x three bands of the Pokémon's height or base stat total;
type = text bands (two) x first type; generation = text bands x three bands of the generation in which the Pokémon appeared; no starters = without the 27 lines of first partner
Pokémon; no starters, no 600 = also without the ten lines that end at a base stat total of 600.
Only the pool ordinary (stages.py). Output <BUILD>/stages/meanings.tsv; the entries about evolving with Claude's reading <BUILD>/stages/evolving.tsv."""
import csv, collections, gzip, pickle, os, re, statistics as s
import numpy as np
import runs as R, stages as ST
C = R.C; T = ST.TAGS(); LS = ('ja', 'en', 'fr', 'de')
M = {  # meaning: (design, group in question, words)
 'small': ('first', 3, dict(ja='小さい 小さな 小柄 小型', en='small tiny', fr='petit minuscule', de='klein winzig')),
 'sleep': ('first', 3, dict(ja='寝る 眠る 眠り', en='sleep asleep', fr='dormir endormir', de='schlafen schlaf')),
 'sea': ('first', 3, dict(ja='海 海底 海水 海面 深海', en='sea ocean', fr='mer océan', de='meer ozean')),
 'prey and hunting': ('first', 3, dict(ja='獲物 狩り 仕留める', en='prey hunt', fr='proie chasser', de='beute jagen')),
 'food and hunting': ('last', 3, dict(ja='獲物 食べる 食う 餌 狩り 仕留める 食べ物 食事 食料', en='prey eat food hunt feed devour meal', fr='proie manger nourriture nourrir chasser dévorer repas', de='beute fressen futter jagen nahrung verspeisen ernähren')),
 'opponents and fighting': ('last', 3, dict(ja='相手 敵 強敵 戦い 戦う 闘い 闘う バトル', en='opponent foe enemy battle fight', fr='adversaire ennemi combat combattre', de='gegner feind kampf kämpfen')),
 'power and strength': ('last', 3, dict(ja='パワー 力 怪力 力強い', en='power powerful strength strong', fr='puissance puissant force fort', de='kraft kräftig stärke stark')),
 'extinct': ('last', 1, dict(ja='絶滅', en='extinct extinction', fr='extinction éteindre disparaître', de='aussterben ausgestorben')),
 'electricity': ('last', 1, dict(ja='電気 電流', en='electricity electric', fr='électricité électrique', de='elektrizität strom elektrisch')),
 'evolving': ('line', 1, dict(ja='進化', en='evolve evolution', fr='évoluer évolution', de='entwickeln entwicklung weiterentwickeln')),
 'fossil': ('line', 2, dict(ja='化石', en='fossil', fr='fossile', de='fossil'))}
PK = {r['species_id']: r for r in ST.rd('pokemon.csv') if r['is_default'] == '1'}; BST = collections.Counter()
for r in ST.rd('pokemon_stats.csv'): BST[r['pokemon_id']] += int(r['base_stat'])
H = {i: int(PK[i]['height']) / 10 for i in PK}; B = {i: BST[PK[i]['id']] for i in PK}; lo = ST.line_of
START = {lo(n) for n in 'Bulbasaur Charmander Squirtle Chikorita Cyndaquil Totodile Treecko Torchic Mudkip Turtwig Chimchar Piplup Snivy Tepig Oshawott Chespin Fennekin Froakie Rowlet Litten Popplio Grookey Scorbunny Sobble Sprigatito Fuecoco Quaxly'.split()}
S600 = {l for l, m in ST.MEMB.items() if ST.STAGES[l] == 3 and l not in START and max(B[i] for i in m) == 600 and not {'1'} & {ST.SP[i]['is_legendary'] for i in m}}
assert len(START) == 27 and len(S600) == 10, (len(START), sorted(ST.NAME[ST.MEMB[l][0]] for l in S600))
TY1 = {}
for u, r in T.items(): TY1.setdefault(r['national_number'], r['type_1'])
def inside(i, u, des): return i in ST.POOL['ordinary'] and not (des == 'first' and ST.depth(i) != 1 or des == 'last' and ST.depth(i) != ST.STAGES[u])
REC = {}
for L in LS:
    d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz'))); REC[L] = [(x[0], x[3], str(int(x[4].split('-')[1])), x[6]) for x in d['recs'] if x[2] == 'dex' and x[4] and x[4].startswith('dex-')]
def strat(D, ws, g, X=None, nb=5, nx=3):
    keys = sorted(D); N = len(keys); b = np.empty(N, int)
    for q, i in enumerate(np.array_split(np.argsort(np.array([len(D[k]) for k in keys]), kind='stable'), nb)): b[i] = q
    if X is None: st = b
    elif isinstance(X[keys[0]], str): st = np.array([f'{X[k]}|{c // 3}' for k, c in zip(keys, b)])
    else:
        c = np.empty(N, int)
        for q, i in enumerate(np.array_split(np.argsort(np.array([X[k] for k in keys]), kind='stable'), nx)): c[i] = q
        st = b * 10 + c
    y = np.array([k[0] == g for k in keys]); u = np.array([bool(D[k] & ws) for k in keys]); per = []; kv = []
    for z in sorted(set(st)): i = st == z; per.append((int(i.sum()), int(y[i].sum()), int(u[i].sum()))); kv.append(int((y & u & i).sum()))
    d = R.dist(per, 0.0); f = int((y & u).sum()); hi, lw = float(d[f:].sum()), float(d[:f + 1].sum()); return R.mh(per, kv), min(hi, lw)
rows = []
for m, (des, g, words) in M.items():
    who = collections.defaultdict(list)
    for i in ST.POOL['ordinary']:
        if inside(i, ST.LINE[i], des): who[(ST.STAGES[ST.LINE[i]], ST.LINE[i])].append(i)
    XH = {k: s.mean(H[i] for i in v) for k, v in who.items()}; XB = {k: max(B[i] for i in v) for k, v in who.items()}; XT = {k: TY1[sorted(v, key=int)[0]] for k, v in who.items()}; XG = {k: min(ST.GEN[i] for i in v) for k, v in who.items()}
    for L in LS:
        ws = set(words[L].split()); D = collections.defaultdict(set)
        for uid, u, i, w in REC[L]:
            if inside(i, u, des): D[(ST.STAGES[u], u)].update(w)
        n = [sum(k[0] == q for k in D) for q in (1, 2, 3)]; x = [sum(k[0] == q and bool(D[k] & ws) for k in D) for q in (1, 2, 3)]; c = []
        for X in (None, XH, XB, XT, XG): c += strat(D, ws, g, X)
        for cut in (START, START | S600): c += strat({k: v for k, v in D.items() if k[1] not in cut}, ws, g)
        rows.append([m, des, ST.LAB[g], L, words[L]] + [v for a, b in zip(x, n) for v in (a, b)] + [f'{v:.3g}' for v in c])
with open(C.p('stages', 'meanings.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['meaning', 'design', 'group_tested', 'language', 'words', 'one', 'of', 'two', 'of', 'three', 'of'] + [f'{a}_{b}' for a in ('text', 'height', 'base_stats', 'type', 'generation', 'no_starters', 'no_starters_600') for b in ('ratio', 'chance')]); w.writerows(rows)
for r in rows: print(*r[:4], ' '.join(f'{a}/{b}={a / b:.0%}' for a, b in zip(r[5:11:2], r[6:12:2])), '|', *r[11:])
# ---- the entries about evolving: Japanese 進化 or English evolve, evolution. Claude's reading: Pokémon that wait for, prepare for or show signs of being close to their own evolution
WAIT = set('''Vulpix Exeggcute Sunkern Remoraid Nincada Makuhita Clamperl Cherubi Riolu Scraggy Vullaby Skrelp Rellor
Metapod Kakuna Kadabra Pupitar Silcoon Cascoon Shelgon Whirlipede Spewpa Charjabug Cosmoem Dottler Timburr'''.split())
W = {L: {x[0]: set(x[3]) for x in REC[L]} for L in ('ja', 'en')}; sp = collections.defaultdict(list)
for u in T:
    if '進化' in W['ja'].get(u, ()) or {'evolve', 'evolution'} & W['en'].get(u, set()): sp[T[u]['national_number']].append(u)
assert WAIT <= {ST.NAME[i] for i in sp}, WAIT - {ST.NAME[i] for i in sp}
with open(C.p('stages', 'evolving.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['stages_of_line', 'position', 'species', 'national_number', 'waits_or_prepares', 'ordinary', 'message'])
    for i in sorted(sp, key=int):
        for u in sorted(sp[i]): w.writerow([ST.STAGES[ST.LINE[i]], ST.depth(i), ST.NAME[i], i, 'yes' if ST.NAME[i] in WAIT else '', 'yes' if i in ST.POOL['ordinary'] else '', u])
o = [i for i in ST.POOL['ordinary'] if ST.KIDS[i]]; far = lambda i: ST.below(i) - 1
from scipy.stats import fisher_exact
a = [sum(ST.NAME[i] in WAIT and far(i) == q for i in o) for q in (1, 2)]; b = [sum(far(i) == q for i in o) for q in (1, 2)]
print('waiting for or preparing for evolution: one stage before the last', a[0], 'of', b[0], '| two before', a[1], 'of', b[1], fisher_exact([[a[0], b[0] - a[0]], [a[1], b[1] - a[1]]])[1])
FOS = {lo(n) for n in 'Omanyte Kabuto Aerodactyl Lileep Anorith Cranidos Shieldon Tirtouga Archen Tyrunt Amaura Dracozolt Arctozolt Dracovish Arctovish'.split()}
print('lines revived from fossils', collections.Counter(ST.STAGES[l] for l in FOS), 'ordinary lines', collections.Counter(ST.STAGES[l] for l in {ST.LINE[i] for i in ST.POOL['ordinary']}))
