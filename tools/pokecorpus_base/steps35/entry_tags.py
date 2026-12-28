"""(new, 12-28) The tags of every Pokédex entry, and the words of each tag with the entries they rest on. The user, 12-28: "You can
differentiate the tags by type and by egg group. They need to be distinct and individually auditable."
  pokedex_tags.tsv: one row per Pokédex entry. type_1, type_2: the types the entry counts under (load.py). egg_group_1, egg_group_2:
    PokeAPI's egg groups of the species; egg_group_from: PokeAPI, or for a baby (and Nidorina, Nidoqueen) the species whose egg groups it takes.
    gender: unknown or known (PokeAPI); Legendary and Mythical species, Ultra Beasts and Paradox Pokémon are named as such and are in neither group (user, 12-28:
    "Can you also add a tag for gender unknown, excluding legendaries and mythicals?").
  type_words_<lang>.tsv, egg_group_words_<lang>.tsv and gender_words_<lang>.tsv: the key words of each group of that tag in the Pokédex (steps 4.3), with
    every newly written entry of the group that has the word (a reprint where an evolution line has no other). The other tag is only named in a column of its own (also_key_for_...).
The tags never mix: each list is counted by its own tag only.
Run after step34.py and groupings.py. Usage: entry_tags.py"""
import os, sys, csv, gzip, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
C = R.C; API = C.POKEAPI; OUT = C.p('steps35')
rd = lambda fn: list(csv.DictReader(open(f'{API}/{fn}', encoding='utf-8')))
EN = {r['egg_group_id']: r['name'] for r in rd('egg_group_prose.csv') if r['local_language_id'] == '9'}
EGG = collections.defaultdict(list); SRC = {}
for r in rd('pokemon_egg_groups.csv'): EGG[r['species_id']].append(EN[r['egg_group_id']])
SP = {r['id']: r for r in rd('pokemon_species.csv')}
NAME = {r['pokemon_species_id']: r['name'] for r in rd('pokemon_species_names.csv') if r['local_language_id'] == '9'}
for i, r in SP.items():
    if r['is_baby'] == '1':
        kids = [q for q in SP if SP[q]['evolves_from_species_id'] == i]
        EGG[i] = sorted({g for q in kids for g in EGG[q]}); SRC[i] = 'parents: ' + ', '.join(NAME[q] for q in kids)
ULTRA = {*range(793, 800), *range(803, 807)}; PARADOX = {*range(984, 996), 1005, 1006, 1009, 1010, *range(1020, 1024)}      # as in groupings.py
GEN = {i: 'Legendary' if r['is_legendary'] == '1' else 'Mythical' if r['is_mythical'] == '1' else 'Ultra Beast' if int(i) in ULTRA else 'Paradox Pokémon' if int(i) in PARADOX else 'Gender unknown' if r['gender_rate'] == '-1' else 'Gender known' for i, r in SP.items()}
for i in ('30', '31'): EGG[i] = list(EGG['29']); SRC[i] = 'line: ' + NAME['29']           # user, 12-28: "Absolutely"
def tsv(fn, head, rows):
    with open(os.path.join(OUT, fn), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(head); w.writerows(rows)
TN = {r['type_id']: r['name'] for r in rd('type_names.csv') if r['local_language_id'] == '9'}; SLOT = collections.defaultdict(set); _pt = collections.defaultdict(list)
for r in sorted(rd('pokemon_types.csv'), key=lambda r: int(r['slot'])): _pt[r['pokemon_id']].append(TN[r['type_id']])
for r in rd('pokemon.csv'): SLOT[r['species_id']].add(tuple(_pt[r['id']]))
def order(i, ty):                                  # the two types in the games' order
    return next((s for s in sorted(SLOT[i]) if set(s) == set(ty)), tuple(sorted(ty)))
TAG = {}; new = collections.defaultdict(set); K = {}
for L in ('ja', 'en', 'fr', 'de'):
    d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))
    ent = {'type': collections.defaultdict(lambda: collections.defaultdict(list)), 'egg': collections.defaultdict(lambda: collections.defaultdict(list)), 'gender': collections.defaultdict(lambda: collections.defaultdict(list))}
    for uid, gi, k, u, s, ty, ws, kept in d['recs']:
        if k != 'dex' or not s or not s.startswith('dex-'): continue
        i = str(int(s.split('-')[1])); ty = order(i, tuple(ty or ()))
        assert TAG.setdefault(uid, (d['games'][gi], i, u, ty)) == (d['games'][gi], i, u, ty), uid
        if kept: new[uid].add(L)
        for w in set(ws):
            for t in ty: ent['type'][t][w].append((uid, u, bool(kept)))
            for g in EGG[i]: ent['egg'][g][w].append((uid, u, bool(kept)))
            ent['gender'][GEN[i]][w].append((uid, u, bool(kept)))
    for tag in ent.values():                                    # a reprint is listed only for an evolution line whose newly written entries lack the word
        for g in tag.values():
            for w, a in g.items(): have = {u for _, u, k in a if k}; g[w] = [(x, u) for x, u, k in a if k or u not in have]
    T = [r for r in csv.DictReader(open(os.path.join(OUT, f'step43_{L}.tsv'), encoding='utf-8'), delimiter='\t') if r['kind'] == 'dex']
    GR = list(csv.DictReader(open(os.path.join(OUT, f'groupings43_{L}.tsv'), encoding='utf-8'), delimiter='\t')); N = [r for r in GR if r['characteristic'] == 'gender']
    E = [r for r in csv.DictReader(open(os.path.join(OUT, f'groupings43_{L}.tsv'), encoding='utf-8'), delimiter='\t') if r['characteristic'] == 'egg group']
    tw = collections.defaultdict(list); ew = collections.defaultdict(list)
    for r in T: tw[r['word']].append(r['type'])
    for r in E: ew[r['word']].append(r['group'])
    un = lambda a: len({u for _, u in a}); lst = lambda a: ' '.join(sorted(x for x, _ in a))
    for r in E: assert un(ent['egg'][r['group']][r['word']]) == int(r['units_of_group']), r
    for r in T: assert un(ent['type'][r['type']][r['word']]) == int(r['units_of_type']), r
    for r in N: assert un(ent['gender'][r['group']][r['word']]) == int(r['units_of_group']), r
    H = ['word', 'evolution_lines', 'entries', 'log2_MH_ratio', 'chance']
    tr = [[r['type'], r['word'], un(a), len(a), r.get('log2_MH_ratio', ''), r.get('chance', ''), ', '.join(ew[r['word']]), lst(a)] for r in T for a in [ent['type'][r['type']][r['word']]]]
    er = [[r['group'], r['word'], un(a), len(a), r['log2_MH_ratio'], r['chance'], ', '.join(tw[r['word']]), lst(a)] for r in E for a in [ent['egg'][r['group']][r['word']]]]
    tsv(f'type_words_{L}.tsv', ['type'] + H + ['also_key_for_egg_group', 'entry_ids'], tr); tsv(f'egg_group_words_{L}.tsv', ['egg_group'] + H + ['also_key_for_type', 'entry_ids'], er)
    nr = [[r['group'], r['word'], un(a), len(a), r['log2_MH_ratio'], r['chance'], ', '.join(tw[r['word']]), ', '.join(ew[r['word']]), lst(a)] for r in N for a in [ent['gender'][r['group']][r['word']]]]
    tsv(f'gender_words_{L}.tsv', ['gender'] + H + ['also_key_for_type', 'also_key_for_egg_group', 'entry_ids'], nr); print(L, 'gender words', collections.Counter(x[0] for x in nr))
    print(L, 'type words', len(tr), 'without an entry', sum(not x[3] for x in tr), '| egg group words', len(er), 'without an entry', sum(not x[3] for x in er), 'also key for a type', sum(bool(x[6]) for x in er))
rows = []
for uid, (g, i, u, ty) in sorted(TAG.items(), key=lambda x: (int(x[1][1]), x[1][0], x[0])):
    e = EGG[i]; rows.append([uid, g, i, NAME[i], u, *(list(ty) + ['', ''])[:2], *(e + ['', ''])[:2], SRC.get(i, 'PokeAPI'), GEN[i], ' '.join(L for L in ('ja', 'en', 'fr', 'de') if L in new[uid])])
    assert len(ty) <= 2 and len(e) <= 2
tsv('pokedex_tags.tsv', ['message', 'game', 'national_number', 'species', 'evolution_line', 'type_1', 'type_2', 'egg_group_1', 'egg_group_2', 'egg_group_from', 'gender', 'newly_written_in'], rows)
print('entries', len(rows), 'species', len({r[2] for r in rows}), 'no type', sum(not r[5] for r in rows), 'no egg group', sum(not r[7] for r in rows), 'baby entries', sum(r[9] != 'PokeAPI' for r in rows))
