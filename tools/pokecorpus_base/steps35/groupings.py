"""Comparisons within each kind of text by characteristics other than type (user, 12-26: "All of these please.", to
item categories for item descriptions, damage class for move descriptions, and colour, shape or habitat for Pokédex
entries; rulebook 5.9a, 12-26: each kind of text is compared within its own kind).

Characteristics, from PokeAPI (the names are PokeAPI's English names):
  item descriptions: the item's category (53 categories with text) and, (new, 12-26) because many categories hold
    only a few items, its pocket (8 pockets);
  move descriptions: the move's damage class (physical, special, status); (new) every move counts under its current
    damage class, as every move counts under its newest type (rulebook 5.9a, 12-18); Shadow moves are left out;
  Pokédex entries: the species' colour, shape and habitat (habitat: the Pokémon of Generations 1-3, the only ones
    PokeAPI gives one; the others are left out of the habitat comparison);
  Pokédex entries, (new, 12-28; asked for by the user) the species' egg groups. (new) A species with two counts in both,
    as a dual type counts under both types, and a group is set against the species that are not in it. PokeAPI has
    babies under Undiscovered; the user, 12-28: "Add babies to the egg group of their parents." So the 19 species that
    PokeAPI marks as babies take the egg groups of the species they evolve into. Nidorina and
    Nidoqueen (30, 31), also Undiscovered, take Nidoran♀'s (29) (user, 12-28: "Absolutely").
  Pokédex entries, (new, 12-28) gender unknown or known. The user: "Can you also add a tag for gender unknown, excluding legendaries
    and mythicals?" Legendary and Mythical species (PokeAPI's marks) are in neither group. The Ultra Beasts and Paradox
    Pokémon, which PokeAPI does not mark as Legendary, are left out of both too (user, 12-28: "Yes please").
A group is the entries of one kind with one value (one colour, one category ...). Items are matched to PokeAPI as in
load.py; (new) HOME's Scarlet/Violet and Legends: Z-A item descriptions also by their index (ITEMINFO_n, PokeAPI's
Generation 9 game index). Items PokeAPI does not have (Pokopia's) have no category and are left out.

The runs are those of steps 4.2-4.4 and 5.3-5.4 for types (step34.py, rescue.py), with the group in place of the type:
  4.2: L2 across the groups of the characteristic, within the kind; style words = K4 key (step34.py) and L2 locked;
  4.3: K5 (the group's units against the units of the other groups of the same kind: evolution lines, moves, items),
       the general-language test, not a style word of the kind (by this characteristic's L2), not set aside; L1 label
       over the games that newly wrote the group's texts; everyday level;
  4.4: K6 per member (evolution line, move, item) against the group's other members, both ends;
  5.3: the words that are "cannot tell" in K5 (1 or 2 units of the group), by mirror groups, full members and full
       and partial members (partial members counted only where linked to the group: places_<lang>.tsv.gz);
  5.4: subject groups, as rescue.py.
A group of words counts once per characteristic group and language, by the words it counts; a pass is recorded for the
group as one meaning, and every word that fell short keeps its label (method, 12-26), as in rescue.py.
Output <BUILD>/steps35/groupings43_<lang>.tsv, groupings44_<lang>.tsv, groupings_rescued.tsv.gz,
groupings_subjects.tsv, groupings_fell_short_<lang>.tsv.gz, groupings.json."""
import os, sys, gzip, pickle, collections, csv, json, re, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
from runs import keyv, key1, lock_words, lockv, low_end, isname
C = R.C; API = C.POKEAPI; OUT = C.p('steps35')
LANGS = ('ja', 'en', 'fr', 'de'); TL = ('en', 'fr', 'de')
def names(fn, idcol):
    return {r[idcol]: r['name'] for r in csv.DictReader(open(f'{API}/{fn}', encoding='utf-8')) if r['local_language_id'] == '9'}
CATN = names('item_category_prose.csv', 'item_category_id'); POCN = names('item_pocket_names.csv', 'item_pocket_id')
COLN = names('pokemon_color_names.csv', 'pokemon_color_id'); SHAN = names('pokemon_shape_prose.csv', 'pokemon_shape_id')
HABN = names('pokemon_habitat_names.csv', 'pokemon_habitat_id'); DCN = names('move_damage_class_prose.csv', 'move_damage_class_id')
ICAT = {r['id']: r['category_id'] for r in csv.DictReader(open(f'{API}/items.csv', encoding='utf-8'))}
CATP = {r['id']: r['pocket_id'] for r in csv.DictReader(open(f'{API}/item_categories.csv', encoding='utf-8'))}
SPEC = {r['id']: (r['color_id'], r['shape_id'], r['habitat_id']) for r in csv.DictReader(open(f'{API}/pokemon_species.csv', encoding='utf-8'))}
MDC = {r['id']: r['damage_class_id'] for r in csv.DictReader(open(f'{API}/moves.csv', encoding='utf-8'))}
G9 = {r['game_index']: r['item_id'] for r in csv.DictReader(open(f'{API}/item_game_indices.csv', encoding='utf-8')) if r['generation_id'] == '9'}
H9 = re.compile(r'\.(SV|ZA)_iteminfo\.ITEMINFO_(\d+)$')
def item_id(uid, u):
    if u.startswith('item-'): return u[5:]
    m = H9.search(uid)
    return G9.get(str(int(m.group(2)))) if m else None
def species(s): return str(int(s.split('-')[1])) if s and s.startswith('dex-') else None
EGGN = names('egg_group_prose.csv', 'egg_group_id'); EGG = collections.defaultdict(list)
for r_ in csv.DictReader(open(f'{API}/pokemon_egg_groups.csv', encoding='utf-8')): EGG[r_['species_id']].append(EGGN[r_['egg_group_id']])
_SP = list(csv.DictReader(open(f'{API}/pokemon_species.csv', encoding='utf-8')))
for r_ in _SP:                                                         # babies: their parents' egg groups
    if r_['is_baby'] == '1':
        up = sorted({g for q in _SP if q['evolves_from_species_id'] == r_['id'] for g in EGG[q['id']]})
        assert up and 'Undiscovered' not in up, r_['identifier']
        EGG[r_['id']] = up
assert EGG['30'] == EGG['31'] == ['Undiscovered']; EGG['30'] = EGG['31'] = list(EGG['29'])
ULTRA = {*range(793, 800), *range(803, 807)}; PARADOX = {*range(984, 996), 1005, 1006, 1009, 1010, *range(1020, 1024)}      # species numbers
GENDER = {r_['id']: 'Gender unknown' if r_['gender_rate'] == '-1' else 'Gender known' for r_ in _SP if r_['is_legendary'] == '0' and r_['is_mythical'] == '0' and int(r_['id']) not in ULTRA | PARADOX}
GROUPINGS = {   # name: (kind, function(uid, user, subject) -> (unit, label) or None)
    'item category': ('item', lambda uid, u, s: (lambda i: ('item-' + i, CATN.get(ICAT.get(i))) if i and ICAT.get(i) in CATN else None)(item_id(uid, u))),
    'item pocket': ('item', lambda uid, u, s: (lambda i: ('item-' + i, POCN.get(CATP.get(ICAT.get(i)))) if i and CATP.get(ICAT.get(i)) in POCN else None)(item_id(uid, u))),
    'damage class': ('move', lambda uid, u, s: (u, DCN[MDC[str(int(s.split('-')[1]))]]) if s and s.startswith('move-') and not s.startswith('move-shadow') and MDC.get(str(int(s.split('-')[1]))) in DCN else None),
    'colour': ('dex', lambda uid, u, s: (u, COLN.get(SPEC.get(species(s), ('',))[0])) if species(s) and SPEC.get(species(s), ('',))[0] in COLN else None),
    'shape': ('dex', lambda uid, u, s: (u, SHAN.get(SPEC.get(species(s), ('', ''))[1])) if species(s) and SPEC.get(species(s), ('', ''))[1] in SHAN else None),
    'habitat': ('dex', lambda uid, u, s: (u, HABN.get(SPEC.get(species(s), ('', '', ''))[2])) if species(s) and SPEC.get(species(s), ('', '', ''))[2] in HABN else None),
    'egg group': ('dex', lambda uid, u, s: (u, tuple(EGG[species(s)])) if species(s) and EGG.get(species(s)) else None),
    'gender': ('dex', lambda uid, u, s: (u, GENDER[species(s)]) if species(s) in GENDER else None),
}
# ---------------- mirror groups (as rescue.py) ----------------
M = pickle.load(gzip.open(os.path.join(OUT, 'mirrors.pkl.gz'))); CAND, WU = M['CAND'], M['WU']
GCT = {X: R.load_gc(X) for X in LANGS}
content = R.content
inv = {L: collections.defaultdict(set) for L in TL}
for L in TL:
    for w, d in CAND[L].items():
        for t in d: inv[L][t].add(w)
def overlap(a, b, L):
    A, B = set(CAND[L].get(a, {})), set(CAND[L].get(b, {}))
    return bool(A) and bool(B) and len(A & B) >= 0.5 * min(len(A), len(B))
def ok(a, b): return sum(overlap(a, b, L) for L in TL) >= 2
def units_of(w): return max(WU[L].get(w, 0) for L in TL)
GROUP = {}
def group_of(w):
    if w not in GROUP:
        near = set()
        for L in TL:
            for t in CAND[L].get(w, {}): near |= inv[L][t]
        near.discard(w); g = [w]
        for v in sorted(near, key=lambda v: (-units_of(v), v)):
            if content('ja', v) and all(ok(v, m) for m in g): g.append(v)
        GROUP[w] = tuple(g)
    return GROUP[w]
_MEM = {}
def members(g, L):
    if (g, L) not in _MEM:
        full, part = set(), set()
        for w in g:
            for t, k in CAND[L].get(w, {}).items(): (full if k == 'full' else part).add(t)
        _MEM[(g, L)] = ({t for t in full if content(L, t)}, {t for t in part - full if content(L, t)})
    return _MEM[(g, L)]
import wn
EN = wn.Wordnet('oewn:2024'); ILI2LEX = {}
for ss in EN.synsets():
    if ss.ili: ILI2LEX[ss.ili.id if hasattr(ss.ili, 'id') else str(ss.ili)] = ss.lexfile()
WNS = {'en': EN, 'fr': wn.Wordnet('omw-fr:1.4'), 'ja': wn.Wordnet('omw-ja:1.4'), 'de': wn.Wordnet('odenet:1.4')}
_SUBJ = {}
def subjects(X, w):
    if (X, w) not in _SUBJ:
        out = set()
        for form in {w, w.capitalize()}:
            for ss in WNS[X].synsets(form):
                if X == 'en': out.add(ss.lexfile())
                elif ss.ili:
                    k = ss.ili.id if hasattr(ss.ili, 'id') else str(ss.ili)
                    if k in ILI2LEX: out.add(ILI2LEX[k])
        _SUBJ[(X, w)] = out
    return _SUBJ[(X, w)]

# ---------------- per language: the groups and their runs ----------------
class Groups:
    def __init__(self, X, recs, games, gname):
        kind, f = GROUPINGS[gname]; self.kind = kind
        self.ent = []; self.T = collections.defaultdict(collections.Counter); self.TG = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        self.MEM = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        self.MEME = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
        self.uid_lab = {}
        for uid, gi, k, u, s, ty, ws, kept in recs:
            if k != kind: continue
            r = f(uid, u, s)
            if not r or not r[1]: continue
            unit, labs = r; labs = labs if isinstance(labs, tuple) else (labs,)     # an entry can be in two groups (egg groups)
            self.ent.append((unit, labs, frozenset(ws)))
            if not kept: continue
            self.uid_lab[uid] = (unit, labs, games[gi])
            for lab in labs:
                self.T[lab].update(ws); self.TG[lab][games[gi]].update(ws); self.MEM[lab][unit].update(ws)
                for w in set(ws): self.MEME[lab][unit][w].add(uid)
        self.labels = sorted(self.T)
        self._k5 = {}
    def k5(self, lab):
        if lab not in self._k5:
            docs = {}
            for unit, l, ws in self.ent: docs.setdefault((1 if lab in l else 0, unit), set()).update(ws)
            self._k5[lab] = R.K5(docs); self._k5[lab].pos = {key: i for i, key in enumerate(self._k5[lab].keys)}
        return self._k5[lab]
def k4_keys(X, kind):
    tgt = X.KF[kind]; n1 = sum(tgt.values())
    gms = [g for g, c in X.KG[kind].items() if sum(c.values())]
    ref = collections.Counter()
    for k in R.KINDS:
        if k != kind:
            for g in gms: ref.update(X.KG[k].get(g, {}))
    ws = [w for w in tgt if w and not isname(w)]
    res = keyv([tgt[w] for w in ws], n1, [ref[w] for w in ws], sum(ref.values()), [len(X.KU[kind][w]) for w in ws])
    return {w for w, r in zip(ws, res) if r == 'key'}
def partial_counts(L, uid_lab):
    """(ja word, translated word) -> Counter uid -> uses linked, from the labelled places (lumped or other links)."""
    P = collections.defaultdict(collections.Counter)
    with gzip.open(os.path.join(OUT, f'places_{L}.tsv.gz'), 'rt', encoding='utf-8') as fh:
        next(fh)
        for line in fh:
            uid, pos, lang, w, lab, linked = line.rstrip('\n').split('\t')
            if lang != 'ja' or not linked or uid not in uid_lab: continue
            for t in linked.split('|'):
                if CAND[L].get(w, {}).get(t) == 'partial': P[(w, t)][uid] += 1
    return P
J = {}; rows43 = {}; rows44 = {}; rrows = []; srows = []
for X in LANGS:
    t0 = time.time()
    Lg = R.Lang(X)
    d = pickle.load(gzip.open(C.p('steps35', f'corpus_{X}.pkl.gz'))); recs, games = d['recs'], d['games']; del d
    K4 = {k: k4_keys(Lg, k) for k in ('item', 'move', 'dex')}
    J[X] = {}; rows43[X] = []; rows44[X] = []
    short_all = {}; GR = {}; GW = {}
    for gname in GROUPINGS:
        G = Groups(Lg, recs, games, gname); GR[gname] = G; kind = G.kind
        S = {'groups': len(G.labels), 'entries newly written': len(G.uid_lab), 'entries in all': len(G.ent),
             'units': {lab: len(G.MEM[lab]) for lab in G.labels}}
        # 4.2
        words = sorted(w for w in Lg.KF[kind] if w and not isname(w))
        l2 = lock_words(words, {lab: G.T[lab] for lab in G.labels})
        style = sorted(w for w in words if l2.get(w) == 'locked' and w in K4[kind])
        S['4.2'] = {'L2': dict(collections.Counter(l2.values())), 'style words': style}
        # 4.3
        S['4.3'] = {}
        for lab in G.labels:
            k5 = G.k5(lab); tf = G.T[lab]; tn = sum(tf.values())
            res = {w: k5.word(w) for w in k5.users if w and not isname(w)}
            key5 = [w for w, r in res.items() if r[0] == 'key']
            gc = dict(zip(key5, keyv([tf[w] for w in key5], max(tn, 1), [Lg.gcrate(w) * R.NREF / 1e6 for w in key5], R.NREF, [2] * len(key5)))) if key5 else {}
            gw = sorted((w for w in key5 if gc.get(w) == 'key' and w not in style and not Lg.setaside(w)), key=lambda w: res[w][3])
            l1 = lock_words(gw, {g: c for g, c in G.TG[lab].items() if sum(c.values())}, three=False)
            short_all[(gname, lab)] = {w for w, r in res.items() if r[0] == 'cannot' and Lg.content(w)}
            GW[(gname, lab)] = set(gw)
            for w in gw:
                r = res[w]
                rows43[X].append([gname, lab, w, r[1], round(float(np.log2(r[2])), 3) if r[2] not in (None, float('inf')) else 'inf', f'{r[3]:.2e}', tf[w], l1[w], Lg.level(w)])
            S['4.3'][lab] = {'units': int(k5.y.sum()), 'K5 key': len(key5), 'second list': sum(1 for r in res.values() if r[0] == 'second'),
                             'dropped by the general-language test': sorted((w for w in key5 if gc.get(w) != 'key'), key=lambda w: -tf[w])[:12],
                             'words': len(gw), 'L1': dict(collections.Counter(l1.values())), 'everyday': dict(collections.Counter(Lg.level(w) for w in gw)),
                             'top': gw[:20], 'cannot tell': len(short_all[(gname, lab)])}
            # 4.4
            mem = G.MEM[lab]; tot = collections.Counter()
            for c in mem.values(): tot.update(c)
            NT = sum(tot.values()); wk = 0; av = 0; ex = []
            for m, c in mem.items():
                n1 = sum(c.values()); ws = [w for w in c if w and not isname(w)]
                if not ws or NT - n1 <= 0: continue
                rr = keyv([c[w] for w in ws], n1, [tot[w] - c[w] for w in ws], NT - n1, [len(G.MEME[lab][m][w]) for w in ws])
                keys = [w for w, x in zip(ws, rr) if x == 'key']
                if keys:
                    wk += 1
                    gk = dict(zip(keys, keyv([c[w] for w in keys], n1, [Lg.gcrate(w) * R.NREF / 1e6 for w in keys], R.NREF, [2] * len(keys))))
                    for w in keys: rows44[X].append([gname, lab, m, w, c[w], tot[w] - c[w], 'high', 'jargon' if gk[w] == 'key' else 'voice'])
                    if len(ex) < 4: ex.append((m, sorted(keys, key=lambda w: -c[w])[:5]))
                for w in gw:
                    if low_end(c[w], n1, tot[w] - c[w], NT - n1) == 'less':
                        av += 1; rows44[X].append([gname, lab, m, w, c[w], tot[w] - c[w], 'low (avoids a group word)', ''])
            S['4.3'][lab]['4.4'] = {'members': len(mem), 'with a key word': wk, 'avoided group words': av, 'examples': ex}
        J[X][gname] = S
        print(X, gname, 'groups', len(G.labels), 'group words', sum(v['words'] for v in S['4.3'].values()), round(time.time() - t0), 's', flush=True)
    # ---------------- 5.3 and 5.4 for these groups ----------------
    J[X]['5.3'] = collections.defaultdict(collections.Counter); J[X]['5.4'] = collections.defaultdict(collections.Counter)
    PC = None
    if X in TL:
        allu = {}
        for gname, G in GR.items(): allu.update(G.uid_lab)
        PC = partial_counts(X, allu)
    shortX = {}
    for (gname, lab), s in short_all.items(): shortX[(gname, lab)] = s
    # where the words that fell short stand
    want = set().union(*shortX.values()) if shortX else set()
    AT = collections.defaultdict(lambda: collections.defaultdict(list))   # (characteristic, group) -> word -> uids
    WS = {uid: ws for uid, gi, k, u, s, ty, ws, kept in recs if kept}
    for gname, G in GR.items():
        for uid, (unit, labs, g_) in G.uid_lab.items():
            for lab in labs:
                for w in set(WS[uid]):
                    if w in shortX.get((gname, lab), ()): AT[(gname, lab)][w].append((uid, unit))
    def mates_of(w):
        if X == 'ja': return [v for v in group_of(w) if v != w]
        out = set()
        for v in inv[X].get(w, ()):
            if content('ja', v): out |= {t for t in CAND[X].get(v, {}) if t != w and content(X, t)}
        return sorted(out)
    MATES = {w: mates_of(w) for w in want}
    fsh = gzip.open(os.path.join(OUT, f'groupings_fell_short_{X}.tsv.gz'), 'wt', encoding='utf-8', newline='')
    fsw = csv.writer(fsh, delimiter='\t', lineterminator='\n')
    fsw.writerow(['characteristic', 'group', 'word', 'uses_there', 'units_there', 'messages_there', 'mirror_groups_passed', 'subject_groups_passed', 'common_group_mates_there'])
    for (gname, lab), short in shortX.items():
        G = GR[gname]; k5 = G.k5(lab); tf = G.T[lab]; tn = max(sum(tf.values()), 1)
        tested = set(); seen = {}; bygroup = collections.Counter(); bysubj = collections.defaultdict(list)
        starts = set()
        if X == 'ja': starts = set(short)
        else:
            for t in short: starts |= {v for v in inv[X].get(t, ()) if content('ja', v)}
        for v in sorted(starts):
            g = tuple(sorted(group_of(v)))
            if g in tested: continue
            tested.add(g)
            if X == 'ja': variants = [('full', [w for w in g if content('ja', w)], None)]
            else:
                full, part = members(g, X)
                variants = [('full', sorted(full), None)]
                if part and PC is not None:
                    cnt = collections.Counter(); us = set(); per = collections.Counter()
                    for w in g:
                        for t in part:
                            for uid, n in PC.get((w, t), {}).items():
                                ul = G.uid_lab.get(uid)
                                if not ul: continue
                                us.add(ul[0])                     # K5: units of every group of this kind (both sides)
                                if lab in ul[1]: cnt[uid] += n; per[t] += n   # the group's own text: the general-language test
                    if us: variants.append(('full+partial', sorted(full), (cnt, us, per)))
            for cname, W, pc in variants:
                if len(W) < 2 and not pc: continue
                P = sorted(pc[2]) if pc else []
                fell = (set(W) | set(P)) & short
                if not fell: continue
                key = (cname, frozenset(W), frozenset(P))
                if pc is None and key in seen: continue
                idx = set()
                for w in W: idx.update(k5.users.get(w, []))
                f = sum(tf[w] for w in W); gcr = sum(Lg.gcrate(w) for w in W) * R.NREF / 1e6
                if pc:
                    for u in pc[1]:
                        for side in (0, 1):
                            if (side, u) in k5.pos: idx.add(k5.pos[(side, u)])
                    f += sum(pc[0].values())
                    for t, n in pc[2].items():
                        gcr += Lg.gcrate(t) * R.NREF / 1e6 * min(1.0, n / max(Lg.KF[G.kind][t], 1))
                r5 = k5.test(idx); rg = key1(f, tn, gcr, R.NREF, 2)
                if key not in seen: seen[key] = False; J[X]['5.3'][f'{gname} {cname}']['tested'] += 1
                if r5[0] == 'key' and rg == 'key' and not seen[key]:
                    seen[key] = True
                    al = sorted((set(W) | set(P)) & GW[(gname, lab)])
                    J[X]['5.3'][f'{gname} {cname}']['passed'] += 1
                    J[X]['5.3'][f'{gname} {cname}']['passed, a word passes alone' if al else 'passed, no word passes alone'] += 1
                    bygroup.update(fell)
                    rrows.append([X, gname, lab, cname, ' '.join(g), ' '.join(W + (['+'] + P if P else [])), f, f'K5 key ({r5[1]} units), general key',
                                  ' '.join(al), ' '.join(sorted(fell)), 'a word of the group passes alone' if al else 'no word of the group passes alone'])
        left = {w for w in short if w not in bygroup}; bysub = collections.defaultdict(set)
        for w in left:
            for s_ in subjects(X, w): bysub[s_].add(w)
        for s_, ws in sorted(bysub.items()):
            if len(ws) < 2: continue
            idx = set()
            for w in ws: idx.update(k5.users.get(w, []))
            r5 = k5.test(idx); f = sum(tf[w] for w in ws)
            rg = key1(f, tn, sum(Lg.gcrate(w) for w in ws) * R.NREF / 1e6, R.NREF, 2)
            J[X]['5.4'][gname]['tested'] += 1
            if r5[0] == 'key' and rg == 'key':
                J[X]['5.4'][gname]['passed'] += 1
                for w in ws: bysubj[w].append(s_)
                srows.append([X, gname, lab, s_, len(ws), ' '.join(sorted(ws, key=lambda w: (-tf[w], w))[:25]), f])
        for w in sorted(short):
            at = AT[(gname, lab)].get(w, []); ids = [x[0] for x in at]
            mt = sorted(((tf[v], v) for v in MATES[w] if v not in short and tf[v] > 0), key=lambda x: (-x[0], x[1]))[:6]
            fsw.writerow([gname, lab, w, tf[w], len({x[1] for x in at}), ' '.join(ids[:10]) + (f' (+{len(ids) - 10})' if len(ids) > 10 else ''),
                          bygroup.get(w, 0), ' '.join(sorted(bysubj.get(w, ()))), ' '.join(f'{v}:{n}' for n, v in mt)])
    fsh.close()
    J[X]['5.3'] = {k: dict(v) for k, v in J[X]['5.3'].items()}; J[X]['5.4'] = {k: dict(v) for k, v in J[X]['5.4'].items()}
    print(X, 'rescue done', round(time.time() - t0), 's', J[X]['5.3'], flush=True)
    del Lg, recs, GR
def tsv(name, header, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(header); w.writerows(rows)
for X in LANGS:
    tsv(f'groupings43_{X}.tsv', ['characteristic', 'group', 'word', 'units_of_group', 'log2_MH_ratio', 'chance', 'count_in_group_text', 'L1', 'everyday_level'], rows43[X])
    tsv(f'groupings44_{X}.tsv', ['characteristic', 'group', 'member', 'word', 'count_in_member', 'count_in_rest', 'end', 'jargon_or_voice'], rows44[X])
with gzip.open(os.path.join(OUT, 'groupings_rescued.tsv.gz'), 'wt', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['language', 'characteristic', 'group', 'count', 'group_ja', 'words_counted', 'uses', 'result', 'words_that_pass_alone', 'rare_words', 'make_up']); w.writerows(rrows)
tsv('groupings_subjects.tsv', ['language', 'characteristic', 'group', 'subject', 'words', 'words_most_used', 'uses'], srows)
json.dump(J, open(os.path.join(OUT, 'groupings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', flush=True)
