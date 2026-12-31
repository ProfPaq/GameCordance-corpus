"""(new, 12-30) Lines whose Pokémon, move or item the lists of the type keyness work (inputs/dex_move_lines.tsv) do not give. Asked for by the user, 12-30:
"Check for similar errors elsewhere.", after 356 Pokédex entries had been found under the wrong Pokémon.

Until then such a line took the Pokémon or move of the first line of its reprint group. A group is a chain of lines that resemble each other two by two, so its first line
can be about another move: HOME's description of Slam stood under Pound, Bank's Hammer Arm under Jump Kick, 558 descriptions in all; event messages of UNITE ("Win 3 ranked
matches") stood under Pin Missile. Files whose lines are numbered, or name their subject in the message ID, are now read by that number or name. Other copies take the
subject of the line they repeat most closely (kinds.py, sources.pkl.gz).

inputs/subject_lines.tsv (message_id, kind, subject, types, from): Pokédex entries and move descriptions.
  moves: HOME (wazainfo files, by the number in the ID), Bank (51), Battle Revolution (1: two lists, numbers from 3257 and from 8663), Stadium (11, from 0), Champions (lines
    the first list had left out), Emerald's tutor list (names in the ID), Pokopia (the game's own list of names).
  Pokédex: the Japanese Red and Green (names in the ID), HOME's own entries (Mewtwo and Mew of Sword and Shield, Weepinbell of LeafGreen), Sleep's regional forms, Pokopia's
    Pokémon with a name of their own, and the Pokédex in other languages that Diamond/Pearl to Black 2/White 2 carry in every version (Platinum 700-705, HeartGold/SoulSilver
    805-810, Black/White 237-243, Black 2/White 2 444-449, and 490 in Japanese kana, by National number; Diamond/Pearl 617, by PokeAPI's text).
inputs/item_lines.tsv (message_id, item, from): item descriptions whose item, by the game's own list of names at the same number, is of another PokeAPI category than the
  item the text was first matched with, or that no text of PokeAPI matches. Several items share a description (An item brought over from a faraway place.); a description
  counts under the first item that has it, and now under the first of its own category.
Usage: subject_lines.py (writes both files, and <BUILD>/check/own_items.pkl.gz; reads the messages of step 1 and PokeAPI). steps35/check_subjects.py checks the result."""
import collections, csv, gzip, os, pickle, re, sys, unicodedata
import config as C, freq as F
from toklib import preclean
API = C.POKEAPI; INP = os.path.join(C.HERE, 'inputs')
rd = lambda f: list(csv.DictReader(open(f'{API}/{f}', encoding='utf-8')))
def norm(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).lower()
    return re.sub(r'[\W_]+', '', s)
plain = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s or '').lower())
OLD = {r['message_id']: r for r in csv.DictReader(open(os.path.join(INP, 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}
TYPE = {r['type_id']: r['name'] for r in rd('type_names.csv') if r['local_language_id'] == '9'}
MOVE = {int(r['id']): TYPE[r['type_id']] for r in rd('moves.csv')}
MOVE_BY = {plain(r['name']): int(r['move_id']) for r in rd('move_names.csv') if r['local_language_id'] == '9'}
DEFAULT = {r['id']: int(r['species_id']) for r in rd('pokemon.csv') if r['is_default'] == '1'}
PT = collections.defaultdict(list)
for r in rd('pokemon_types.csv'):
    if r['pokemon_id'] in DEFAULT: PT[DEFAULT[r['pokemon_id']]].append(TYPE[r['type_id']])
SID = {plain(r['identifier']): int(r['id']) for r in rd('pokemon_species.csv')}
EMPTY = re.compile(r"^\s*$|^\[~ \d+\]$|_NULL_|^This move can.t be used\.|only just been documented|^This is a newly discovered")
def one(t):
    """the text of a message in the first language that has it; nothing for a dash, a question mark or N/A in the place of a text"""
    return next((t[l] for l in ('en', 'ja', 'ja-Hrkt', 'fr', 'de', 'it', 'es', 'ko') if t.get(l)), '') if any(len(norm(x)) >= 8 for x in t.values() if x) else ''
OUT = {}
def move(mid, n, src): OUT[mid] = ('move', f'move-{n:05d}', MOVE[n], src)
def dex(mid, n, src, types=None): OUT[mid] = ('dex', f'dex-{n:04d}', ','.join(types or PT[n]), src)
# ---- moves ----
for uid, mid, stem, row, t in C.messages('HOME'):
    m = re.match(r'home\.nx\.wazainfo_\w+?\.WAZAINFO_[A-Z]+_(\d+)(?:_\d+)?$', mid)
    if m and int(m[1]) in MOVE and not EMPTY.search(one(t)): move(mid, int(m[1]), 'number in the message ID')
for uid, mid, stem, row, t in C.messages('Bank'):
    m = re.match(r'bank\.51\.(\d+)$', mid)
    if m and int(m[1]) in MOVE and not EMPTY.search(one(t)): move(mid, int(m[1]), 'number in the message ID')
for uid, mid, stem, row, t in C.messages('BattleRevolution'):
    m = re.match(r'pbr\.1\.(\d+)$', mid); n = int(m[1]) if m else 0
    k = n - 3256 if 3257 <= n <= 3723 else n - 8662 if 8663 <= n <= 9129 else None
    if k and not EMPTY.search(one(t)): move(mid, k, f'number less {n - k}')
for uid, mid, stem, row, t in C.messages('Stadium'):
    m = re.match(r'stad\.11\.(\d+)$', mid)
    if m and not EMPTY.search(one(t)): move(mid, int(m[1]) + 1, 'number plus 1')
for uid, mid, stem, row, t in C.messages('Champions'):
    m = re.match(r'cmp\.wazainfo_syn\.WAZAINFO_SYN_(\d+)(?:_\d+)?$', mid)
    if m and mid not in OLD and int(m[1]) in MOVE and one(t) and not one(t).startswith('[~'): move(mid, int(m[1]), 'number in the message ID')
for uid, mid, stem, row, t in C.messages('Emerald'):
    m = re.match(r'e\.script\.BattleFrontier_Lounge7\.BattleFrontier_Lounge7_Text_(\w+)Desc$', mid)
    if m: move(mid, MOVE_BY[plain(m[1])], 'name in the message ID')
PN = {mid.rsplit('_', 1)[1]: t.get('en') for uid, mid, stem, row, t in C.messages('Pokopia') if mid.startswith('pokopia.Move_Name.')}
for uid, mid, stem, row, t in C.messages('Pokopia'):
    if mid.startswith('pokopia.Move_Description.') and one(t): move(mid, MOVE_BY[plain(PN[mid.rsplit('_', 1)[1]])], "the game's list of names")
# ---- Pokédex entries ----
for uid, mid, stem, row, t in C.messages('RedBlue'):
    m = re.match(r'rb\.dex_text\^RG\.(\w+)DexEntry$', mid)
    if m: dex(mid, SID[plain(m[1])], 'name in the message ID')
for uid, mid, stem, row, t in C.messages('HOME'):
    m = re.match(r'home\.nx\.zukan_comment_(?:sword|shield|lg)\.ZKN_(?:SWORD_|SHIELD_|LG_0)(150|151|070)_000$', mid)
    if m: dex(mid, int(m[1]), 'number in the message ID')
SLEEP = {'7006': (37, ['Ice']), '7007': (38, ['Ice', 'Fairy']), '7045': (58, ['Fire', 'Rock']), '7046': (59, ['Fire', 'Rock']), '7054': (194, ['Poison', 'Ground']), '8001': (849, None)}
for uid, mid, stem, row, t in C.messages('Sleep'):
    m = re.match(r'sleep\.MD_pokedex_data\.md_pokedex_data_desc_(\d+)$', mid)
    if m and m[1] in SLEEP: dex(mid, SLEEP[m[1]][0], "the game's list of names", SLEEP[m[1]][1])
POKOPIA = {'0099': 151, '0308': 465, '0309': 25, '0310': 235, '0311': 820, '0312': 143, '0313': 959, '0332': 479}      # Mew, Professor Tangrowth, Peakychu, Smearguru, Chef Dente, Mosslax, Tinkmaster, Stereo Rotom
for uid, mid, stem, row, t in C.messages('Pokopia'):
    m = re.match(r'pokopia\.Pokedex_Entry\.Pokedex_Entry_(\d+)$', mid)
    if m and m[1] in POKOPIA: dex(mid, POKOPIA[m[1]], 'the text')
OTHER = {'Platinum': r'pt\.70[0-5]\.(\d+)$', 'HeartGoldSoulSilver': r'hgss\.(?:80[5-9]|810)\.(\d+)$', 'BlackWhite': r'bw\.common\.(?:23[7-9]|24[0-3])\.(\d+)$', 'Black2White2': r'b2w2\.common\.(?:44[4-9]|490)\.(\d+)$'}
for g, rx in OTHER.items():
    for uid, mid, stem, row, t in C.messages(g):
        m = re.match(rx, mid)
        if m and 1 <= int(m[1]) <= 493 and one(t): dex(mid, int(m[1]), 'the Pokédex in another language, number in the message ID')
BYTEXT = collections.defaultdict(set)
for r in rd('pokemon_species_flavor_text.csv'):
    n = norm(r['flavor_text']).replace('é', 'e')
    if len(n) > 12: BYTEXT[n].add(int(r['species_id']))
SIX = collections.defaultdict(set); L617 = []              # Diamond/Pearl 617: fourteen entries, each in six languages one after the other
for uid, mid, stem, row, t in C.messages('DiamondPearl'):
    m = re.match(r'dp\.617\.(\d+)$', mid)
    if m and one(t):
        L617.append((mid, int(m[1]) // 6))
        for x in t.values(): SIX[int(m[1]) // 6] |= BYTEXT.get(norm(x).replace('é', 'e'), set())
left = 0
for mid, k in L617:
    s = SIX[k]
    if len(s) == 1: dex(mid, min(s), 'the Pokédex in another language, by the text')
    else: left += 1; print('  no single match', mid, s)
print('Diamond/Pearl 617 without a match', left)
clash = [m for m in OUT if m in OLD]; assert not clash, clash[:5]
with open(os.path.join(INP, 'subject_lines.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['message_id', 'kind', 'subject', 'types', 'from'])
    for m in sorted(OUT): w.writerow([m, *OUT[m]])
print('subject_lines.tsv', len(OUT), collections.Counter((m.split('.')[0], v[0]) for m, v in OUT.items()))
# ---- items ----
IDENT = collections.defaultdict(set); INM = collections.defaultdict(set)
for r in rd('items.csv'): IDENT[plain(r['identifier'])].add(r['id'])
ICAT = {r['id']: r['category_id'] for r in rd('items.csv')}
for r in rd('item_names.csv'):
    if r['local_language_id'] in ('1', '11', '9', '5', '6'): INM[norm(r['name'])].add(r['item_id'])
GIDX = {(r['generation_id'], r['game_index']): r['item_id'] for r in rd('item_game_indices.csv')}
TEXT = collections.defaultdict(list)                          # text -> the items that have it, as PokeAPI lists them
for r in rd('item_flavor_text.csv'):
    if r['language_id'] in ('1', '11', '9', '5', '6'):
        n = norm(r['flavor_text'])
        if len(n) >= 8 and r['item_id'] not in TEXT[n]: TEXT[n].append(r['item_id'])
# description file -> (names file, difference of the numbers, generation of PokeAPI's game indices)
PAIR = {'dp.343': ('dp.344', 0, '4'), 'pt.391': ('pt.392', 0, '4'), 'hgss.221': ('hgss.222', 0, '4'), 'bw.common.53': ('bw.common.54', 0, '5'), 'b2w2.common.63': ('b2w2.common.64', 0, '5'),
        'xy.common.99': ('xy.common.96', 0, '6'), 'oras.common.117': ('oras.common.114', 0, '6'), 'sm.common.35': ('sm.common.36', 0, '7'), 'usum.common.39': ('usum.common.40', 0, '7'), 'bank.7': ('bank.8', 0, '7'),
        'lgpe.iteminfo': ('lgpe.itemname', 0, '7'), 'swsh.iteminfo': ('swsh.itemname', 0, '8'), 'bdsp.ss_iteminfo': ('bdsp.ss_itemname', 0, '8'), 'la.iteminfo': ('la.itemname', 0, '8'),
        'sv.iteminfo': ('sv.itemname', 0, '9'), 'za.iteminfo': ('za.itemname', 0, '9'), 'home.nx.BDSP_iteminfo': ('home.nx.itemname', 0, '8'), 'home.nx.LPLE_iteminfo': ('home.nx.itemname', 0, '7'),
        'home.nx.SV_iteminfo': ('home.nx.itemname', 0, '9'), 'home.nx.SWSH_iteminfo': ('home.nx.itemname', 0, '8'), 'home.nx.ZA_iteminfo': ('home.nx.itemname', 0, '9'), 'cmp.iteminfo_syn': ('cmp.itemname', 0, '9'),
        'dp.569': ('dp.569', 62, '4'), 'pt.628': ('pt.628', 62, '4'), 'hgss.191': ('hgss.191', 42, '4'),          # the treasures of the Underground, the prizes of the Battle Frontier: names, then descriptions
        'bdsp.dp_underground_info': ('bdsp.dp_underground_name', 0, None),
        'pbr.1': ('pt.392', 1523, '4'),                                       # Battle Revolution's items, in the order of Platinum's list
        'colo.100': ('colo.50', 5000, None), 'xd.100': ('xd.50', 5000, None), 'stad2.9': ('stad2.8', 0, None), 'stad2.11': ('stad2.10', 0, None), 'stad.12': ('stad.39', 0, None)}
SPAN = {'dp.569': (62, 121), 'pt.628': (62, 121), 'hgss.191': (396, 437), 'pbr.1': (1524, 1987)}
SHORT = {'maxelixer': 'maxelixir', 'xdefend': 'xdefense', 'xspecial': 'xspatk', 'bluapricorn': 'blueapricorn', 'ylwapricorn': 'yellowapricorn', 'grnapricorn': 'greenapricorn', 'whtapricorn': 'whiteapricorn',
         'blkapricorn': 'blackapricorn', 'pnkapricorn': 'pinkapricorn'}                                   # the names in Gold/Silver's message IDs
NEEDN = {v[0] for v in PAIR.values()}; NAMES = collections.defaultdict(dict); LINES = []
last = lambda k: re.search(r'(\d+)$', k)
for g in C.ORDER:
    for uid, mid, stem, row, t in C.messages(g):
        u, k = mid.rsplit('.', 1); m = last(k)
        if u in NEEDN and m: NAMES[u].setdefault(int(m[1]), t)
        if u in PAIR and m and (u not in SPAN or SPAN[u][0] <= int(m[1]) <= SPAN[u][1]): LINES.append((mid, u, int(m[1]), t))
        if u in ('gs.descriptions', 'c.descriptions') and k.endswith('Desc') and mid not in OLD: LINES.append((mid, u, k[:-4], t))
def strip(s): return re.sub(r'\s*\d+\s*(BP|ＢＰ|PCo|GP)\s*$', '', unicodedata.normalize('NFKC', re.sub(r'\[VAR [^\]]*\][^\[]*$', '', s) if '[VAR NUMBRNCH' in s else s))
OWN = {}                                                      # item description -> the items of that name, for steps35/check_subjects.py
rows, cnt = [], collections.Counter(); SEEN = {}                     # (text, category) -> the first item whose description it is, for the texts PokeAPI does not have
for mid, u, n, t in LINES:
    if EMPTY.search(one(t)) or 'PP/' in one(t): continue
    texts = [norm(t.get(l)) for l in ('ja', 'ja-Hrkt', 'en', 'fr', 'de')]
    cur = next((TEXT[x][0] for x in texts if len(x) >= 8 and x in TEXT), None)       # the item it counted under
    if u in PAIR:
        nu, off, gen = PAIR[u]
        if u == 'hgss.191': off = 23 if n == 402 else 43 if 403 <= n <= 421 else 42                       # Rare Candy stands elsewhere in the list of names
        nm = NAMES[nu].get(n - off)
        if not nm: cnt['no name'] += 1; continue
        sets = [INM[norm(strip(nm[l]))] for l in ('en', 'ja', 'ja-Hrkt', 'fr', 'de') if nm.get(l) and norm(strip(nm[l])) in INM]
        own = set.intersection(*sets) if sets else set()
        if len(own) > 1 and gen and GIDX.get((gen, str(n))) in own: own = {GIDX[(gen, str(n))]}
    else: own = set(IDENT.get(SHORT.get(plain(n), plain(n)), ())) or set(INM.get(norm(re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', n)), ()))
    if not own: cnt['name not in PokeAPI'] += 1; continue
    OWN[mid] = own
    if cur and ICAT[cur] in {ICAT[i] for i in own}: cnt['right category'] += 1; continue
    i = min(own, key=int)
    same = [j for x in texts if len(x) >= 8 for j in TEXT.get(x, ()) if ICAT[j] == ICAT[i]]         # the first item of its own category that has the text
    i = same[0] if same else next((SEEN[(x, ICAT[i])] for x in texts if len(x) >= 8 and (x, ICAT[i]) in SEEN), i)
    for x in texts:
        if len(x) >= 8: SEEN.setdefault((x, ICAT[i]), i)
    rows.append((mid, i, 'another category' if cur else 'no text in PokeAPI')); cnt[rows[-1][2]] += 1
with open(os.path.join(INP, 'item_lines.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['message_id', 'item', 'from']); w.writerows(sorted(rows))
os.makedirs(C.p('check'), exist_ok=True)
with gzip.open(C.p('check', 'own_items.pkl.gz'), 'wb') as fh: pickle.dump(OWN, fh, protocol=5)
print('item_lines.tsv', len(rows), dict(cnt), collections.Counter((m.rsplit('.', 1)[0], w) for m, i, w in rows).most_common(40))
