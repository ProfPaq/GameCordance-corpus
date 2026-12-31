"""(new, 12-30) Is every Pokédex entry filed under the right Pokémon? Until the twelfth run it was not:
  - Scarlet and Violet number 106 of the 120 Pokémon of Generation 9 by an index of their own (936 is Dolliv, 1004 Armarouge). inputs/dex_move_lines.tsv, taken from
    the type keyness work of 12-18, read that index as the National number, so 248 entries, and their copies in HOME, TCG Pocket and Pokopia, counted under another Pokémon.
  - Black 2 and White 2 list the entries of forms after number 649 (651-677 Unown, 678-680 Castform ...). The same file read those as Pokémon 651-732.
  - The Zen Mode of Unova's Darmanitan had the types of the Galarian one.
The inputs are corrected. This script reads every entry of the corpus made by load.py and compares its Pokémon with two outside sources that give the same text:
HOME's copies, whose message IDs hold the National number, and PokeAPI's table of Pokédex texts (Red to Scarlet and Violet).
It also writes inputs/dex_copies.tsv (argument write): the copies in HOME and Bank that carry the number of another Pokémon, or of a form of other types, than the one
they count under.
Usage: check_species.py [write]. Stops with an error when an entry stands under the wrong Pokémon."""
import os, sys, csv, gzip, pickle, collections, re, unicodedata, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
INP = os.path.join(C.HERE, 'inputs')
KC = dict(NO='の ', WO='を ', WA='は ', NI='に ', GA='が ', TTE='って', TA='た', TO='と ', DE='で ', MO='も ', DA='だ', KA='か')
def norm(t):
    """the letters of a text, without line breaks, control codes and the short forms of the oldest games"""
    t = re.sub(r'\{text_start\}', '', t or ''); t = re.sub(r'\{([^|{}]*)\|[^{}]*\}', r'\1', t); t = re.sub(r'<([A-Z]+)>', lambda m: KC.get(m[1], ' '), t).replace('#MON', 'POKéMON').replace('#', 'POKé')
    t = re.sub(r'<[^>]*>|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]', ' ', t)
    return re.sub(r'[\W_]', '', unicodedata.normalize('NFKC', t)).lower().replace('é', 'e')
SUB = {}                                                      # message -> (species number, types)
for L in ('ja', 'en', 'fr', 'de'):
    d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))
    for uid, gi, k, u, s, ty, ws, kept in d['recs']:
        if k == 'dex' and s and s.startswith('dex-'): SUB[uid] = (int(s.split('-')[1]), ty)
TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)):
        if q[0] in SUB: TX[q[0]] = q[4]
HID = re.compile(r'home\.nx\.zukan_comment_\w+\.ZKN_\w+?_(\d+)_(\d+)$')
OUTSIDE = collections.defaultdict(set)
for u, t in TX.items():
    m = HID.match(u)
    if m:
        for L in ('ja', 'en', 'fr', 'de'):
            n = norm(t.get(L))
            if len(n) > 12: OUTSIDE[n].add(int(m[1]))
for r in csv.DictReader(open(f'{C.POKEAPI}/pokemon_species_flavor_text.csv', encoding='utf-8')):
    if r['language_id'] in ('1', '11', '9', '5', '6') and len(norm(r['flavor_text'])) > 12: OUTSIDE[norm(r['flavor_text'])].add(int(r['species_id']))
INFILE = {r['message_id'] for f in ('dex_move_lines.tsv', 'subject_lines.tsv') for r in csv.DictReader(open(os.path.join(INP, f), encoding='utf-8'), delimiter='\t')}
right = wrong = 0; bad = []; none = collections.Counter(); copies = []
BYFORM = {}                                                   # (species, form number) -> types, from the entries of the games themselves
for u, (sp, ty) in SUB.items():
    m = re.search(r'_(\d+)_(\d+)$', u)
    if m and not u.startswith('home.') and int(m[1]) == sp: BYFORM[(sp, int(m[2]))] = ty
SPT = collections.defaultdict(collections.Counter)
for u, (sp, ty) in SUB.items(): SPT[sp][ty] += 1
for u, (sp, ty) in sorted(SUB.items()):
    m = HID.match(u); b = re.match(r'bank\.\d+\.(\d+)$', u)
    s = {int(m[1])} if m else next((OUTSIDE[n] for n in (norm(TX[u].get(L)) for L in ('en', 'ja', 'fr', 'de')) if len(n) > 12 and n in OUTSIDE), None)
    if s is None: none[u.split('.')[0]] += 1; continue
    num = int(m[1]) if m else int(b[1]) if b else None
    form = BYFORM.get((sp, int(m[2]))) if m and num == sp and u not in INFILE else None    # (12-30) the types of the form: Silvally's eighteen share one text
    if form and form != ty: copies.append((u, num, form)); right += 1; continue
    if sp in s and not (num and num in s and num != sp): right += 1; continue
    if not num and len(s) == 1 and u not in INFILE: num = min(s)                       # a card or another copy without a number
    if num and num in s and u not in INFILE: copies.append((u, num, BYFORM.get((num, int(m[2]) if m else 0)) or SPT[num].most_common(1)[0][0]))
    if sp not in s: wrong += 1; bad.append((u, sp, sorted(s)))
if 'write' in sys.argv:
    old = {r['message_id']: r for r in csv.DictReader(open(os.path.join(INP, 'dex_copies.tsv'), encoding='utf-8'), delimiter='\t')}
    for u, num, ty in copies: old[u] = {'message_id': u, 'subject': f'dex-{num:04d}', 'types': ','.join(sorted(ty))}
    with open(os.path.join(INP, 'dex_copies.tsv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['message_id', 'subject', 'types'])
        for u in sorted(old): w.writerow([old[u][k] for k in ('message_id', 'subject', 'types')])
    print('copies written', len(old))
print('Pokédex entries', len(SUB), '| under the right Pokémon', right, '| wrong', wrong, '| no outside text', dict(none)); print('copies that need a row in dex_copies.tsv', len(copies))
for b in bad[:40]: print('  wrong', *b)
if 'write' not in sys.argv: assert not bad and not copies, 'Pokédex entries under the wrong Pokémon'
