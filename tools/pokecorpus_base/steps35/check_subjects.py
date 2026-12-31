"""(new, 12-30) Does every move and item description count under its own move or item, and as the right kind of text? The user, 12-30: "Check for similar errors elsewhere.",
after 356 Pokédex entries had been found under the wrong Pokémon (check_species.py). It had not: 3 numbered move descriptions stood under Pound, 558 copies under
another move than their own, 6,040 lines had their kind from a line they only resemble through others (../kinds.py), and 124 item descriptions stood in another category.
  moves: the number in the message ID against the move the line counts under; and PokeAPI's table of move descriptions, by the text: the move must be one that has it.
  items: the item by the game's own list of names (../subject_lines.py) against the item the line counts under: the same category, since several items share a text.
  kinds: every line of a file that holds one kind by its name (wazainfo, iteminfo, tokuseiinfo, zukan_comment, btl_...) has that kind.
Usage: check_subjects.py. Stops with an error when a line is wrong."""
import os, sys, csv, gzip, pickle, collections, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, freq as F
from toklib import preclean
def norm(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).lower()
    return re.sub(r'[\W_]+', '', s)
REC = {}
for L in ('ja', 'en', 'fr', 'de'):
    for uid, gi, k, u, s, ty, ws, kept in pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))['recs']: REC[uid] = (k, u, s, ty)
KIND = pickle.load(gzip.open(C.p('kinds', 'kinds.pkl.gz')))
# ---- moves ----
TYPE = {r['type_id']: r['name'] for r in csv.DictReader(open(f'{C.POKEAPI}/type_names.csv', encoding='utf-8')) if r['local_language_id'] == '9'}
MT = {int(r['id']): TYPE[r['type_id']] for r in csv.DictReader(open(f'{C.POKEAPI}/moves.csv', encoding='utf-8'))}
TEXT = collections.defaultdict(set)
for r in csv.DictReader(open(f'{C.POKEAPI}/move_flavor_text.csv', encoding='utf-8')):
    n = norm(r['flavor_text'])
    if len(n) >= 12: TEXT[n].add(int(r['move_id']))
NUM = [(r'(?:WAZAINFO|WAZAINFO_[A-Z]+|WAZAINFO_SYN)_(\d+)(?:_\d+)?$', 0), (r'^bank\.51\.(\d+)$', 0), (r'^stad\.11\.(\d+)$', 1), (r'^pbr\.1\.(3[2-7]\d\d)$', -3256), (r'^pbr\.1\.([89]\d\d\d)$', -8662),
       (r'^(?:dp\.58[67]|pt\.64[56]|hgss\.74[89]|bw\.common\.20[23]|b2w2\.common\.40[12]|xy\.common\.1[34]|oras\.common\.1[56]|sm\.common\.11[23]|usum\.common\.11[78])\.(\d+)$', 0)]
bad = []; n = collections.Counter(); none = collections.Counter()
for g in C.ORDER:
    for uid, mid, stem, row, t in C.messages(g):
        if uid not in REC or REC[uid][0] != 'move': continue
        k, u, s, ty = REC[uid]
        if s is None or s.startswith('move-shadow'): none[mid.rsplit('.', 1)[0]] += s is None; continue
        i = int(s.split('-')[1]); num = next((int(m[1]) + d for rx, d in NUM for m in [re.search(rx, mid)] if m), None)
        if num is not None and num in MT and not (g == 'SwordShield' and 'gwaza' in mid):
            n['number'] += 1
            if num != i: bad.append(('move, number', mid, i, num))
        has = set().union(*[TEXT.get(norm(x), set()) for x in t.values() if x] or [set()])
        if has:
            n['text'] += 1
            if i not in has: bad.append(('move, text', mid, i, sorted(has)[:4]))
        if MT.get(i) not in (ty or ()): bad.append(('move, type', mid, i, ty))
print('move descriptions checked by their number', n['number'], '| by their text', n['text'], '| without a move', sum(none.values()), dict(none.most_common(12)))
# ---- items ----
CAT = {r['id']: r['category_id'] for r in csv.DictReader(open(f'{C.POKEAPI}/items.csv', encoding='utf-8'))}
OWN = pickle.load(gzip.open(C.p('check', 'own_items.pkl.gz'))); c = collections.Counter()
for uid, (k, u, s, ty) in REC.items():
    own = OWN.get(uid.split('~')[0])
    if k != 'item' or not own: c['item, no name to check' if k == 'item' else 'x'] += 1; continue
    if not u.startswith('item-'): bad.append(('item, none', uid, u, sorted(own)[:3])); continue
    c['item'] += 1
    if CAT[u[5:]] not in {CAT[i] for i in own}: bad.append(('item, category', uid, u, sorted(own)[:3]))
print('item descriptions checked by their name', c['item'], '| without a name to check', c['item, no name to check'])
# ---- kinds ----
FILE = [('move', re.compile(r'(?i)wazainfo')), ('item', re.compile(r'(?i)iteminfo')), ('ability', re.compile(r'(?i)tokuseiinfo')), ('dex', re.compile(r'(?i)zukan_comment')), ('battle', re.compile(r'(?i)\.(ss_)?btl_(state|set|std|attack|app|ui)'))]
kc = collections.Counter()
for uid, k in KIND.items():
    unit = uid.split('~')[0].rsplit('.', 1)[0]
    f = next((a for a, rx in FILE if rx.search(unit)), None)
    if f is None or unit.startswith('unite'): continue
    kc[(f, k)] += 1
    if k in ('dex', 'move', 'item', 'ability', 'dialogue', 'description') and k != f: bad.append(('kind', uid, k, f))
print('kinds by the name of the file', dict(kc))
for b in bad[:60]: print('  wrong', *b)
print('wrong', len(bad), collections.Counter(b[0] for b in bad))
assert not bad, 'move or item descriptions under the wrong subject or kind'
