"""Step 5.3 (rescue by mirror groups) and 5.4 (subject groups) of drafts/proposed-method.md on all of PokéCorpus, with
the rare words tracked apart from rescue (method, 12-26).

Which words: those step34.py lists as falling short (rare in step 3; "cannot tell" in K3 per game, in K4 or L2 per kind
of text, in K5 per type), in any language, and their mirrors (mirrors.py).
5.3.1 The group, from the alignment alone: start from the Japanese word (for a translated word, from each Japanese word
it is a candidate of); join Japanese words whose candidate sets overlap by at least half of the smaller set in at least
two of English, French and German, every pair of the group (trial of 12-25, CHOICE). Full and partial members of the
group: the union of its words' members (a word full for one of them is full). A group counts once per level, context
and language, by the words it counts, however many words lead to it.
5.3.2 The group counts as one word and the run in which its word fell short is repeated, in every language: Japanese
counts the group's words; a translation counts its full members (count "full"), and again with the partial members
counted only where they are linked to a word of the group (count "full+partial"). (new, 12-26) Where the reference has
no links (the general corpus of K1, the other franchises of K2), a partial member's reference count is scaled by the
share of its uses in PokéCorpus that are linked to the group.
5.3.3 Rescued: the group passes the test a single word has to pass at that level, in a language where one of the
group's words fell short there. Step 3: it leaves the rare pile (and the pile it lands in is given). 4.1: K3 key in
that game. 4.2: K4 key and L2 locked (Pokédex, moves); K4 key for the kinds without types. 4.3: K5 key and key
against the general corpus. The pass is recorded for the group as one meaning (rescued.tsv.gz), with the words of the
group that pass the same test on their own.
5.3.4-5 Every word that fell short keeps its label, whether a group of it passes or not: fell_short_<lang>.tsv.gz has
one row per word, level and context (its uses, units and message IDs there, the groups that passed, its common
group-mates), rare_words_<lang>.tsv.gz one row per word (its uses and places in the whole franchise). A common
group-mate is not rare at that level: for a Japanese word, the other words of its group; for a translated word, the
other candidates of the Japanese words it is a candidate of (method, step 10, near-synonym check).
5.4 Subject groups: the words whose mirror groups did not pass, by subject: the lexicographer files of Open English
WordNet 2024 (English; French, German and Japanese through the wordnets linked to it by the Interlingual Index: omw-fr
1.4, OdeNet 1.4, omw-ja 1.4), the trial's classification (CHOICE). Words of one subject that fell short at the same
level and in the same game, kind or type, two or more, count as one word and repeat the run; a subject that passes is
nominated there. Its words keep their label too.
Output <BUILD>/steps35/rescued.tsv.gz, subjects.tsv, fell_short_<lang>.tsv.gz, rare_words_<lang>.tsv.gz,
step53-54.json."""
import os, sys, gzip, pickle, collections, csv, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
from runs import key1, lockv
C = R.C
LANGS = ('ja', 'en', 'fr', 'de'); TL = ('en', 'fr', 'de')
OUT = C.p('steps35')
M = pickle.load(gzip.open(os.path.join(OUT, 'mirrors.pkl.gz')))
CAND, WU, OCC, OCCU, GAMES = M['CAND'], M['WU'], M['occ'], M['occu'], M['games']
RES = {X: pickle.load(gzip.open(os.path.join(OUT, f'rescue_{X}.pkl.gz'))) for X in LANGS}
GC = {X: R.load_gc(X) for X in LANGS}
def content(X, w): return bool(w) and not R.isname(w) and not GC[X].get(w, (0, '', False))[2]
inv = {L: collections.defaultdict(set) for L in TL}
for L in TL:
    for w, d in CAND[L].items():
        for t in d: inv[L][t].add(w)
def overlap(a, b, L):
    A, B = set(CAND[L].get(a, {})), set(CAND[L].get(b, {}))
    return bool(A) and bool(B) and len(A & B) >= 0.5 * min(len(A), len(B))
def ok(a, b): return sum(overlap(a, b, L) for L in TL) >= 2
def units(w): return max(WU[L].get(w, 0) for L in TL)
GROUP = {}
def group_of(w):
    if w not in GROUP:
        near = set()
        for L in TL:
            for t in CAND[L].get(w, {}): near |= inv[L][t]
        near.discard(w); g = [w]
        for v in sorted(near, key=lambda v: (-units(v), v)):
            if content('ja', v) and all(ok(v, m) for m in g): g.append(v)
        GROUP[w] = tuple(g)
    return GROUP[w]
_MEM = {}
def members(g, L):
    if (g, L) in _MEM: return _MEM[(g, L)]
    _MEM[(g, L)] = _members(g, L); return _MEM[(g, L)]
def _members(g, L):
    full, part = set(), set()
    for w in g:
        for t, k in CAND[L].get(w, {}).items(): (full if k == 'full' else part).add(t)
    return {t for t in full if content(L, t)}, {t for t in part - full if content(L, t)}
# ---- the groups to test: (level, context) -> {frozenset(group)} ----
def contexts(X):
    r = RES[X]['rescue']
    yield ('3', ''), r['3']
    for g, s in r['4.1'].items(): yield ('4.1', g), s
    for k, s in r['4.2'].items(): yield ('4.2', k), s
    for kt, s in r['4.3'].items(): yield ('4.3', kt), s
TODO = collections.defaultdict(set); SHORT = {}
CANON = {}   # set of Japanese words -> one tuple, so that a group reached from several words counts once
for X in LANGS:
    for lc, s in contexts(X):
        SHORT[(X,) + lc] = s
        for w in s:
            starts = [w] if X == 'ja' else [v for v in inv[X].get(w, ()) if content('ja', v)]
            for v in starts:
                g = group_of(v)
                if len(g) < 2 and not any(len(members(g, L)[0]) >= 2 or members(g, L)[1] for L in TL): continue
                TODO[lc].add(CANON.setdefault(frozenset(g), tuple(sorted(g, key=lambda x: (-units(x), x)))))
print('groups to test', sum(map(len, TODO.values())), {k: sum(len(v) for lc, v in TODO.items() if lc[0] == k) for k in ('3', '4.1', '4.2', '4.3')}, flush=True)

# ---- the tests ----
_PP = {}
def partial_parts(g, part, L):
    if (g, L) not in _PP: _PP[(g, L)] = _partial_parts(g, part, L)
    return _PP[(g, L)]
def _partial_parts(g, part, L):
    """Linked uses of the partial members: Counter (gi, kind, types) -> uses; set of (gi, kind, unit); per member uses."""
    c = collections.Counter(); us = set(); per = collections.Counter()
    gs = set(g)
    for w in gs:
        for t in part:
            o = OCC[L].get((w, t))
            if o:
                c.update(o); us |= OCCU[L][(w, t)]
                per[t] += sum(o.values())
    return c, us, per
gi_of = {g: i for i, g in enumerate(GAMES)}
class Tester:
    def __init__(self, X):
        self.X = R.Lang(X); self.refs = {}; self.kref = {}
    def k3ref(self, g):
        if g not in self.refs: self.refs[g] = (self.X.k3_ref(g), [h for h in self.X.L3M if h != g and h not in R.FAMILY.get(g, ())])
        return self.refs[g]
    def scaled(self, per, field):
        """reference count of partial members, scaled by their linked share of their PokéCorpus uses."""
        X = self.X; s = 0.0
        for t, n in per.items():
            tot = X.F[t] or X.KF['move'][t] or 1
            share = min(1.0, n / tot)
            s += (X.gcrate(t) * R.NREF / 1e6 if field == 'gc' else X.O[t]) * share
        return s
    def test(self, level, ctx, W, pc=None):
        """W: words counted in full; pc: (Counter, units, per member) of linked partial uses, or None."""
        X = self.X; c, pu, per = pc if pc else (collections.Counter(), set(), collections.Counter())
        if level == '3':
            f = sum(X.F[w] for w in W) + sum(n for (gi, k, ty), n in c.items() if k in R.STORY)
            us = set().union(*(X.U[w] for w in W)) | {u for gi, k, u in pu if k in R.STORY}
            gc = sum(X.gcrate(w) for w in W) * R.NREF / 1e6 + self.scaled(per, 'gc')
            o = sum(X.O[w] for w in W) + self.scaled(per, 'o')
            k1 = key1(f, X.N, gc, R.NREF, len(us)); k2 = key1(f, X.N, o, X.NO, len(us))
            names = sorted(X.L3M)
            row = [sum(X.G[g][w] for w in W) + sum(n for (gi, k, ty), n in c.items() if k in R.STORY and GAMES[gi] == g) for g in names]
            l3 = str(lockv([row], [sum(X.L3M[g].values()) for g in names])[0])
            pile = ('franchise lockword' if l3 == 'locked' else 'franchise keyword' if 'key' in (k1, k2)
                    else 'rare' if (k1, k2, l3) == ('cannot', 'cannot', 'cannot') else 'ordinary')
            return pile != 'rare', f'{pile} (K1 {k1}, K2 {k2}, L3 {l3})', f
        if level == '4.1':
            g = ctx; ref, rgames = self.k3ref(g); gi = gi_of[g]
            f = sum(X.G[g][w] for w in W) + sum(n for (i, k, ty), n in c.items() if k in R.STORY and i == gi)
            rs = set(gi_of[h] for h in rgames)
            fr = sum(ref[w] for w in W) + sum(n for (i, k, ty), n in c.items() if k in R.STORY and i in rs)
            us = set().union(*(X.GU[g][w] for w in W)) | {u for i, k, u in pu if k in R.STORY and i == gi}
            r = key1(f, sum(X.G[g].values()), fr, sum(ref.values()), len(us))
            return r == 'key', f'K3 {r}', f
        if level == '4.2':
            kind = ctx
            if kind not in self.kref:
                gms = [g for g, cc in X.KG[kind].items() if sum(cc.values())]
                ref = collections.Counter()
                for k in R.KINDS:
                    if k != kind:
                        for g in gms: ref.update(X.KG[k].get(g, {}))
                self.kref[kind] = (ref, {gi_of[g] for g in gms})
            ref, gis = self.kref[kind]
            f = sum(X.KF[kind][w] for w in W) + sum(n for (i, k, ty), n in c.items() if k == kind)
            fr = sum(ref[w] for w in W) + sum(n for (i, k, ty), n in c.items() if k != kind and i in gis)
            us = set().union(*(X.KU[kind][w] for w in W)) | {u for i, k, u in pu if k == kind}
            k4 = key1(f, sum(X.KF[kind].values()), fr, sum(ref.values()), len(us))
            if kind in ('dex', 'move'):
                Ts = [T for T in R.TYPES if X.TY[(kind, T)]]
                row = [sum(X.TY[(kind, T)][w] for w in W) + sum(n for (i, k, ty), n in c.items() if k == kind and ty and T in ty) for T in Ts]
                l2 = str(lockv([row], [sum(X.TY[(kind, T)].values()) for T in Ts])[0])
                return (k4 == 'key' and l2 == 'locked'), f'K4 {k4}, L2 {l2}', f
            return k4 == 'key', f'K4 {k4} (no types)', f
        if level == '4.3':
            kind, T = ctx; k5 = X.k5(kind, T)
            idx = set()
            for w in W: idx.update(k5.users.get(w, []))
            if pu:
                pos = {key: i for i, key in enumerate(k5.keys)} if not hasattr(k5, 'pos') else k5.pos
                k5.pos = pos
                for i, k, u in pu:
                    if k == kind:
                        for side in (0, 1):
                            if (side, u) in pos: idx.add(pos[(side, u)])
            r5 = k5.test(idx)
            tf = X.TY[(kind, T)]
            f = sum(tf[w] for w in W) + sum(n for (i, k, ty), n in c.items() if k == kind and ty and T in ty)
            gc = sum(X.gcrate(w) for w in W) * R.NREF / 1e6 + self.scaled(per, 'gc')
            rg = key1(f, max(sum(tf.values()), 1), gc, R.NREF, 2)
            return (r5[0] == 'key' and rg == 'key'), f'K5 {r5[0]} ({r5[1]} units), general {rg}', f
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
# ---- what a single word does in the same test (for the words of a group that pass on their own) ----
def tsv_rows(name): return csv.DictReader(open(os.path.join(OUT, name), encoding='utf-8'), delimiter='\t')
ALONE = {}
for X in LANGS:
    a = collections.defaultdict(set)
    for r in tsv_rows(f'step41_{X}.tsv'): a[('4.1', r['game'])].add(r['word'])
    for r in tsv_rows(f'step42_{X}.tsv'):
        if r['kind'] in ('dex', 'move'):
            if r['style_word'] == '1': a[('4.2', r['kind'])].add(r['word'])
        elif r['K4'] == 'key': a[('4.2', r['kind'])].add(r['word'])   # no types: K4 is the whole test
    for kt, ws in RES[X]['type_words'].items(): a[('4.3', kt)] = set(ws)
    a[('3', '')] = {w for w, p in RES[X]['pile'].items() if p != 'rare'}
    ALONE[X] = a
def ctxname(ctx): return ' '.join(ctx) if isinstance(ctx, tuple) else ctx

# ---- names of units, for reading ----
API = C.POKEAPI
SPN = {r['pokemon_species_id']: r['name'] for r in csv.DictReader(open(f'{API}/pokemon_species_names.csv', encoding='utf-8')) if r['local_language_id'] == '9'}
CHAIN = collections.defaultdict(list)
for r in csv.DictReader(open(f'{API}/pokemon_species.csv', encoding='utf-8')): CHAIN[r['evolution_chain_id']].append((r['is_baby'], int(r['id'])))
CHAINN = {c: SPN.get(str(min(v)[1]), '?') + "'s line" for c, v in CHAIN.items()}
MVN = {r['move_id']: r['name'] for r in csv.DictReader(open(f'{API}/move_names.csv', encoding='utf-8')) if r['local_language_id'] == '9'}
ITN = {r['item_id']: r['name'] for r in csv.DictReader(open(f'{API}/item_names.csv', encoding='utf-8')) if r['local_language_id'] == '9'}
def unitname(u):
    if u.startswith('line-'): return CHAINN.get(u[5:], u)
    if u.startswith('move-') and u[5:].isdigit(): return MVN.get(str(int(u[5:])), u) + ' (move)'
    if u.startswith('item-'): return ITN.get(u[5:], u) + ' (item)'
    if u.startswith('unit-'): return u[5:].split('|')[-1] + ' (text file)'
    return u[4:] + ' (text)' if u.startswith('grp-') else u
FAM = {}
for fam in R.REFJSON['families']:
    for g in fam: FAM[g] = '/'.join(fam)

SUB = collections.defaultdict(collections.Counter); srows = []
rows = []; S = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)); EX = collections.defaultdict(list)
SUMM = {}
for X in LANGS:
    t0 = time.time(); T_ = Tester(X); L_ = T_.X; _PP.clear()
    BYGROUP = collections.defaultdict(list)     # (level, ctx, word) -> groups that passed and count the word
    BYSUBJ = collections.defaultdict(list)      # (level, ctx, word) -> subjects that passed and count the word
    for lc in sorted(TODO, key=str):
        level, ctx = lc; short = SHORT.get((X,) + lc, set()); alone = ALONE[X].get(lc, set()); seen = {}
        for g in sorted(TODO[lc]):
            if X == 'ja': variants = [('full', [w for w in g if content('ja', w)], None)]
            else:
                full, part = members(g, X)
                variants = [('full', sorted(full), None)]
                if part and ((full | part) & short): variants.append(('full+partial', sorted(full), partial_parts(g, part, X)))
            for cname, W, pc in variants:
                if len(W) < 2 and not pc: continue       # the same as a single word
                P = sorted(pc[2]) if pc else []
                fell = (set(W) | set(P)) & short
                if not fell: continue
                key = (cname, frozenset(W), frozenset(P))
                if pc is None and key in seen: continue  # the same words: the same result
                passed, res, f = T_.test(level, ctx, W, pc)
                if key not in seen: S[(level, X)][cname]['tested'] += 1; seen[key] = False
                if not passed or seen[key]: continue
                seen[key] = True; S[(level, X)][cname]['passed'] += 1
                al = sorted((set(W) | set(P)) & alone)
                mk = 'a word of the group passes alone' if al else ('every word fell short' if set(W) | set(P) <= short else 'words that fell short and words that failed')
                S[(level, X)][cname][mk] += 1
                for w in fell: BYGROUP[(level, ctx, w)].append((cname, g))
                rows.append([level, ctxname(ctx), X, cname, ' '.join(g), ' '.join(W + (['+'] + P if P else [])), f, res, ' '.join(al), ' '.join(sorted(fell)), mk])
    print(X, 'mirror groups tested', round(time.time() - t0), 's', flush=True)
    # ---- 5.4 subject groups ----
    for lc in sorted({k[1:] for k in SHORT if k[0] == X}, key=str):
        level, ctx = lc
        left = {w for w in SHORT[(X,) + lc] if (level, ctx, w) not in BYGROUP}
        bysub = collections.defaultdict(set); nosub = 0
        for w in left:
            ss = subjects(X, w)
            if not ss: nosub += 1
            for s_ in ss: bysub[s_].add(w)
        SUB[(level, X)]['words left after 5.3'] += len(left); SUB[(level, X)]['with no subject'] += nosub
        for s_, ws in sorted(bysub.items()):
            if len(ws) < 2: continue
            passed, res, f = T_.test(level, ctx, sorted(ws))
            SUB[(level, X)]['subject groups tested'] += 1
            if passed:
                SUB[(level, X)]['passed'] += 1
                for w in ws: BYSUBJ[(level, ctx, w)].append(s_)
                srows.append([level, ctxname(ctx), X, s_, len(ws), ' '.join(sorted(ws, key=lambda w: (-L_.F[w], w))[:30]), f, res])
    print(X, 'subject groups tested', round(time.time() - t0), 's', flush=True)
    # ---- 5.3.4-5: the rare words, with their counts, places and common group-mates ----
    recs = pickle.load(gzip.open(C.p('steps35', f'corpus_{X}.pkl.gz')))['recs']
    want = set().union(*(s for k, s in SHORT.items() if k[0] == X))
    idx = collections.defaultdict(list); allgames = collections.defaultdict(collections.Counter)
    for i, (uid, gi, k, u, s, ty, ws, kept) in enumerate(recs):
        for w in set(ws):
            if w in want:
                allgames[w][gi] += 1
                if kept: idx[w].append(i)
    def mates_of(w):
        if X == 'ja': return [v for v in group_of(w) if v != w]
        out = set()
        for v in inv[X].get(w, ()):
            if content('ja', v): out |= {t for t in CAND[X].get(v, {}) if t != w and content(X, t)}
        return sorted(out)
    MATES = {w: mates_of(w) for w in want}
    def uses(level, ctx, w):
        if level == '3': return L_.F[w]
        if level == '4.1': return L_.G[ctx][w]
        if level == '4.2': return L_.KF[ctx][w]
        return L_.TY[ctx][w]
    def here(level, ctx, i):
        uid, gi, k, u, s, ty, ws, kept = recs[i]
        if level == '3': return k in R.STORY
        if level == '4.1': return k in R.STORY and GAMES[gi] == ctx
        if level == '4.2': return k == ctx
        return k == ctx[0] and ty is not None and ctx[1] in ty
    where = collections.defaultdict(lambda: collections.defaultdict(list)); nrow = 0
    with gzip.open(os.path.join(OUT, f'fell_short_{X}.tsv.gz'), 'wt', encoding='utf-8', newline='') as fh:
        w_ = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w_.writerow(['level', 'context', 'word', 'run', 'uses_there', 'units_there', 'messages_there', 'mirror_groups_passed', 'subject_groups_passed', 'common_group_mates_there'])
        for lc in sorted({k[1:] for k in SHORT if k[0] == X}, key=str):
            level, ctx = lc; short = SHORT[(X,) + lc]
            for w in sorted(short):
                ii = [i for i in idx[w] if here(level, ctx, i)]
                us = {recs[i][3] for i in ii}; n = uses(level, ctx, w)
                if level == '3': run = 'K1, K2, L3'
                elif level == '4.1': run = 'K3'
                elif level == '4.2': run = 'K4' if (L_.KF[ctx][w] < 2 or len(L_.KU[ctx][w]) < 2) else 'L2'
                else: run = 'K5'
                if run != 'L2': where[w][level].append(ctxname(ctx))
                mt = sorted(((uses(level, ctx, v), v) for v in MATES[w] if v not in short and uses(level, ctx, v) > 0), key=lambda x: (-x[0], x[1]))[:6]
                ids = [recs[i][0] for i in ii]
                w_.writerow([level, ctxname(ctx), w, run, n, len(us), ' '.join(ids[:10]) + (f' (+{len(ids) - 10})' if len(ids) > 10 else ''),
                             len(BYGROUP.get((level, ctx, w), ())), ' '.join(sorted(BYSUBJ.get((level, ctx, w), ()))), ' '.join(f'{v}:{n_}' for n_, v in mt)])
                nrow += 1
    # one row per rare word: a keyword run of steps 3-4.3 could not judge it somewhere (L2 alone does not make a word rare)
    CL = collections.Counter(); hid = collections.Counter(); rr = []
    for w, lv in where.items():
        ii = idx[w]; us = collections.Counter(recs[i][3] for i in ii); gm = collections.Counter(GAMES[recs[i][1]] for i in ii); kd = collections.Counter(recs[i][2] for i in ii)
        fam = {FAM.get(g, g) for g in gm}
        rf = RES[X]['pile'].get(w) == 'rare'
        tie = ('one unit, one installment' if len(us) == 1 and len(fam) == 1 else 'one unit, several installments' if len(us) == 1 else
               'one installment' if len(fam) == 1 else 'several installments')
        if tie == 'one installment': tie += ', one kind of text' if len(kd) == 1 else ', several kinds of text'
        elif tie == 'several installments': tie += ', one kind of text' if len(kd) == 1 else ', several kinds of text'
        grp = '3' in lv and bool(BYGROUP.get(('3', '', w))); sbj = '3' in lv and bool(BYSUBJ.get(('3', '', w)))
        if rf:
            CL[('franchise', tie)] += 1
            hid['rare in the franchise'] += 1; hid['a mirror group passed'] += grp; hid['a subject group passed'] += sbj; hid['neither passed'] += not (grp or sbj)
            hid['one newly written use'] += len(ii) == 1
        else: CL[('not rare in the franchise', tie)] += 1
        mt = sorted(((L_.F[v] or L_.KF['move'][v], v) for v in MATES[w] if RES[X]['pile'].get(v) not in (None, 'rare')), key=lambda x: (-x[0], x[1]))[:8]
        ids = [recs[i][0] for i in ii]
        ag = allgames[w]
        rr.append([w, int(rf), RES[X]['pile'].get(w, 'only in move descriptions'), sum(L_.KF[k][w] for k in R.KINDS), len(ii), len(us), len(gm), len(kd), tie,
                   ' '.join(f'{g}:{n}' for g, n in gm.most_common()), ' '.join(f'{k}:{n}' for k, n in kd.most_common()),
                   '; '.join(f'{unitname(u)}:{n}' for u, n in us.most_common(5)), sum(ag.values()), ' '.join(GAMES[g] for g in sorted(ag)),
                   '' if L_.gcrate(w) != L_.gcrate(w) else round(L_.gcrate(w), 3), L_.level(w), L_.O[w],
                   ' '.join(lv.get('4.1', ())), ' '.join(lv.get('4.2', ())), '; '.join(lv.get('4.3', ())),
                   '',   # filled below: the levels where a mirror group of the word passed
                   ' '.join(f'{v}:{n_}' for n_, v in mt), ' '.join(ids[:20]) + (f' (+{len(ids) - 20})' if len(ids) > 20 else '')])
    passed_at = collections.defaultdict(list)
    for (l, c, w) in BYGROUP: passed_at[w].append(f'{l} {ctxname(c)}'.strip())
    for r in rr: r[20] = '; '.join(sorted(passed_at.get(r[0], ())))
    rr.sort(key=lambda r: (-r[1], r[4], r[0]))
    with gzip.open(os.path.join(OUT, f'rare_words_{X}.tsv.gz'), 'wt', encoding='utf-8', newline='') as fh:
        w_ = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w_.writerow(['word', 'rare_in_the_franchise', 'pile', 'uses', 'messages', 'units', 'games', 'kinds', 'where_all_its_uses_are', 'uses_by_game', 'uses_by_kind', 'units_named',
                     'messages_with_reprints', 'games_with_reprints', 'general_rate_per_million', 'everyday_level', 'other_franchises_uses',
                     'rare_in_games', 'rare_in_kinds', 'rare_in_types', 'mirror_group_passed_at', 'common_group_mates', 'message_ids'])
        w_.writerows(rr)
    SUMM[X] = {'words that fell short somewhere': len(want), 'rows by word, level and context': nrow, 'rare words (a keyword run could not judge them somewhere)': len(rr),
               'rare in the franchise': dict(hid), 'where all uses are': {f'{a}: {b}': n for (a, b), n in sorted(CL.items())},
               'rare words with a common group-mate': sum(1 for r in rr if r[21]), 'rare in the franchise, with a common group-mate': sum(1 for r in rr if r[21] and r[1])}
    print(X, 'rare words', json.dumps(SUMM[X], ensure_ascii=False), round(time.time() - t0), 's', flush=True)
    del T_, L_, recs, idx, allgames, rr
with gzip.open(os.path.join(OUT, 'rescued.tsv.gz'), 'wt', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['level', 'context', 'language', 'count', 'group_ja', 'words_counted', 'uses', 'result', 'words_that_pass_alone', 'rare_words', 'make_up'])
    w.writerows(rows)
with open(os.path.join(OUT, 'subjects.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['level', 'context', 'language', 'subject', 'words', 'words_most_used', 'uses', 'result'])
    w.writerows(srows)
J = {f'{lv} {X}': {c: dict(v) for c, v in d.items()} for (lv, X), d in S.items()}
J['5.4'] = {f'{lv} {X}': dict(v) for (lv, X), v in SUB.items()}
J['rare words'] = SUMM
json.dump(J, open(os.path.join(OUT, 'step53-54.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('5.3 and 5.4 saved', flush=True)
