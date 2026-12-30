"""Steps 3-5 of drafts/proposed-method.md on all of PokéCorpus: the counted text, read from the base tables of step 1.

For each language (ja, en, fr, de) and each message of the kinds counted (kinds.py: the story-and-lore kinds dex, item,
dialogue, description, and move descriptions, which the type runs of step 4.3 count, rulebook 5.9a) whose version in
that language is the language's own (langid.py; for Japanese, config.ja_usable): the words it counts under (forms
tables of step 1, a split reading's second word and a fused form's further words included).

Users (the "2 speakers" of the rulebook's general key rule) and units (step 5.1), (new, 12-26) by kind:
  dex: the evolution line (PokeAPI evolution_chain_id of the entry's Pokémon); move: the move;
  item: the item (PokeAPI item flavor text matched as kinds.py matches it, else any line of its reprint group that
  matched), else the reprint group; description: the reprint group; dialogue: the text unit (game, file, message ID
  minus its last part: one map, script or message file).
Newly written (method, "Reprints count once"; "Members big enough to judge"): per language, in release order, a message
is left out when its words are the same sequence as an earlier counted message's, or when it is in the same reprint
group (reprints.py) as an earlier counted message and their sets of words overlap by at least 80 % of the larger set
(reprints.py's measure, on this language's words; lines of under 5 different words only by the same sequence). It
belongs to the game that first wrote it. A retranslated reprint is newly written in the language that retranslated it.
The order is the release order (config.ORDER) with HOME, Bank and Champions last (12-26, corrected): they collect other
games' texts (pokemon_reference.json leaves them out of every reference), and their files are updated with each later
game. With HOME and Bank at their own release dates, the Pokédex entries, item and move descriptions of Omega Ruby and
Alpha Sapphire, Sun and Moon, Legends: Arceus, Scarlet and Violet, Legends: Z-A and others counted as HOME's or Bank's.
Output <BUILD>/steps35/corpus_<lang>.pkl.gz."""
import sys, os, gzip, pickle, collections, csv, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, freq as F
from toklib import preclean
LANGS = tuple(sys.argv[1:]) or ('ja', 'en', 'fr', 'de')
COUNTED = {'dex', 'item', 'dialogue', 'description', 'move'}
STORY = {'dex', 'item', 'dialogue', 'description'}
INP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'inputs')
KIND = pickle.load(gzip.open(C.p('kinds', 'kinds.pkl.gz')))
GROUP = pickle.load(gzip.open(C.p('reprints', 'groups.pkl.gz')))
SUBJ = {r['message_id']: r['subject'] for r in csv.DictReader(open(os.path.join(INP, 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}
TYPES = {r['message_id']: frozenset(r['types'].split(',')) for r in csv.DictReader(open(os.path.join(INP, 'dex_move_types.tsv'), encoding='utf-8'), delimiter='\t')}
# (12-30) copies of entries in HOME and Bank whose text two Pokémon share or nearly share (Groudon and Kyogre, Solgaleo and Lunala, Karrablast and Shelmet, seven Ultra
# Beasts): the reprint group would give them the first of the two. inputs/dex_copies.tsv (check_species.py) gives the Pokémon by the number in the message ID.
COPY = {r['message_id']: (r['subject'], frozenset(r['types'].split(','))) for r in csv.DictReader(open(os.path.join(INP, 'dex_copies.tsv'), encoding='utf-8'), delimiter='\t')}
EV = {int(r['id']): r['evolution_chain_id'] for r in csv.DictReader(open(f'{C.POKEAPI}/pokemon_species.csv', encoding='utf-8'))}
LANGID = {1: 'ja-Hrkt', 11: 'ja', 9: 'en', 5: 'fr', 6: 'de'}
def norm(s):
    s = unicodedata.normalize('NFKC', F.clean(preclean(s or ''))).lower()
    return re.sub(r'[\W_]+', '', s)
ITEMF = {}
for r in csv.DictReader(open(f'{C.POKEAPI}/item_flavor_text.csv', encoding='utf-8')):
    if int(r['language_id']) in LANGID:
        n = norm(r['flavor_text'])
        if len(n) >= 8: ITEMF.setdefault(n, r['item_id'])
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
# ---- pass 1: messages, subjects, users ----
MSG = []            # (uid, game index, kind, mid, stem, group first)
item_of = {}        # uid -> item id
grp_subj, grp_item = {}, {}
for gi, g in enumerate(games):
    for uid, mid, stem, row, t in C.messages(g):
        k = KIND.get(uid)
        if k not in COUNTED: continue
        grp, first = GROUP.get(uid, (None, uid))
        MSG.append((uid, gi, k, mid, stem, first))
        if mid in SUBJ: grp_subj.setdefault(first, (SUBJ[mid], TYPES.get(mid)))
        if k == 'item':
            for L in ('ja', 'ja-Hrkt', 'en', 'fr', 'de'):
                it = ITEMF.get(norm(t.get(L)))
                if it: item_of[uid] = it; grp_item.setdefault(first, it); break
def user_of(uid, gi, k, mid, stem, first):
    """(user, subject, types) of a message."""
    if k in ('dex', 'move'):
        s, ty = (SUBJ[mid], TYPES.get(mid)) if mid in SUBJ else COPY.get(mid) or grp_subj.get(first, (None, None))
        if s is None: return ('grp-' + first, None, None)
        if s.startswith('dex'): return ('line-' + EV[int(s.split('-')[1])], s, ty)
        return (s, s, ty)
    if k == 'item':
        it = item_of.get(uid) or grp_item.get(first)
        return (('item-' + it) if it else ('grp-' + first), None, None)
    if k == 'description': return ('grp-' + first, None, None)
    return ('unit-' + games[gi] + '|' + stem + '|' + mid.rsplit('.', 1)[0], None, None)
USER = {m[0]: user_of(*m) for m in MSG}
MSG_BY = collections.defaultdict(list)
for m in MSG: MSG_BY[m[1]].append(m)
print('messages counted', len(MSG), collections.Counter(m[2] for m in MSG), flush=True)
# ---- pass 2: words per language ----
COLLECT = ('Bank', 'HOME', 'Champions')
NEWORDER = sorted(enumerate(games), key=lambda x: (x[1] in COLLECT, x[0]))
os.makedirs(C.p('steps35'), exist_ok=True)
for L in LANGS:
    recs = []; seen_seq = set(); kept_sets = collections.defaultdict(list); stat = collections.Counter()
    intern = {}
    for gi, g in NEWORDER:
        LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
        FM = pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz')))
        JS = {u: v[1] for u, v in pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz'))).items()} if L == 'ja' else None
        for uid, mgi, k, mid, stem, first in MSG_BY[gi]:
            ok = C.ja_usable(LG.get(uid), JS.get(uid, '')) if L == 'ja' else C.tr_usable(LG.get(uid), L)
            if not ok or uid not in FM: stat['not own'] += 1; continue
            forms, fixes, also = FM[uid]
            ws = [w for w in forms if w]
            for i in sorted(also):
                ex = also[i]
                ws += ex if isinstance(ex, (list, tuple)) else ex.split(' ')
            if not ws: stat['no words'] += 1; continue
            ws = tuple(intern.setdefault(w, w) for w in ws)
            kept = True
            if ws in seen_seq: kept = False; stat['same sequence'] += 1
            else:
                seen_seq.add(ws); s_ = frozenset(ws)
                if len(s_) >= 5:
                    for o in kept_sets[first][-50:]:
                        if len(s_ & o) / max(len(s_), len(o)) >= 0.8: kept = False; stat['reprint (80 %)'] += 1; break
                    if kept: kept_sets[first].append(s_)
            if kept: stat['newly written'] += 1
            u, s, ty = USER[uid]
            recs.append((uid, gi, k, u, s, ty, ws, kept))
    with gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz'), 'wb', compresslevel=3) as fh:
        pickle.dump({'games': games, 'recs': recs, 'stat': dict(stat)}, fh, protocol=5)
    print(L, len(recs), dict(stat), flush=True)
