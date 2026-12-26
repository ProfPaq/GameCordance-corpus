"""Step 5.3 (rescue by mirror groups) and 5.4 (subject groups) of drafts/proposed-method.md on all of PokéCorpus.

Which words: those step34.py lists as falling short (rare in step 3; "cannot tell" in K3 per game, in K4 or L2 per kind
of text, in K5 per type), in any language, and their mirrors (mirrors.py).
5.3.1 The group, from the alignment alone: start from the Japanese word (for a translated word, from each Japanese word
it is a candidate of); join Japanese words whose candidate sets overlap by at least half of the smaller set in at least
two of English, French and German, every pair of the group (trial of 12-25, CHOICE). Full and partial members of the
group: the union of its words' members (a word full for one of them is full).
5.3.2 The group counts as one word and the run in which its word fell short is repeated, in every language: Japanese
counts the group's words; a translation counts its full members (count "full"), and again with the partial members
counted only where they are linked to a word of the group (count "full+partial"). (new, 12-26) Where the reference has
no links (the general corpus of K1, the other franchises of K2), a partial member's reference count is scaled by the
share of its uses in PokéCorpus that are linked to the group.
5.3.3 Rescued: the group passes the test a single word has to pass at that level, in a language where one of the
group's words fell short there. Step 3: it leaves the rare pile (and the pile it lands in is given). 4.1: K3 key in
that game. 4.2: K4 key and L2 locked (Pokédex, moves); K4 key for the kinds without types. 4.3: K5 key and key
against the general corpus.
5.4 Subject groups: the words not rescued, by subject: the lexicographer files of Open English WordNet 2024 (English;
French, German and Japanese through the wordnets linked to it by the Interlingual Index: omw-fr 1.4, OdeNet 1.4,
omw-ja 1.4), the trial's classification (CHOICE). Words of one subject that fell short at the same level and in the same
game, kind or type, two or more, count as one word and repeat the run; a subject that passes is nominated there.
Output <BUILD>/steps35/rescue.tsv, subjects.tsv, step53-54.json."""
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
for X in LANGS:
    for lc, s in contexts(X):
        SHORT[(X,) + lc] = s
        for w in s:
            starts = [w] if X == 'ja' else [v for v in inv[X].get(w, ()) if content('ja', v)]
            for v in starts:
                g = group_of(v)
                if len(g) < 2 and not any(len(members(g, L)[0]) >= 2 or members(g, L)[1] for L in TL): continue
                TODO[lc].add(g)
print('groups to test', sum(map(len, TODO.values())), {k: sum(len(v) for lc, v in TODO.items() if lc[0] == k) for k in ('3', '4.1', '4.2', '4.3')}, flush=True)

# ---- the tests ----
def partial_parts(g, part, L):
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
SUB = collections.defaultdict(collections.Counter); srows = []
rows = []; S = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)); EX = collections.defaultdict(list)
RESCUED = collections.defaultdict(set)   # (X, level, ctx) -> words rescued in X
for X in LANGS:
    t0 = time.time(); T_ = Tester(X)
    for lc, groups in TODO.items():
        level, ctx = lc; short = SHORT.get((X,) + lc, set())
        for g in groups:
            if X == 'ja': variants = [('full', [w for w in g if content('ja', w)], None)]
            else:
                full, part = members(g, X)
                variants = [('full', sorted(full), None)]
                if part: variants.append(('full+partial', sorted(full), partial_parts(g, part, X)))
            for cname, W, pc in variants:
                if not W and not pc: continue
                if len(W) < 2 and not pc and (X == 'ja' or len(W) < 2): continue   # the same as a single word
                fell = set(W) & short
                if pc: fell |= set(pc[2]) & short
                passed, res, f = T_.test(level, ctx, W, pc)
                S[(level, X)][cname]['tested'] += 1
                if fell: S[(level, X)][cname]['tested, a word fell short'] += 1
                if passed and fell:
                    S[(level, X)][cname]['rescued'] += 1
                    RESCUED[(X, level, ctx)] |= set(W) | (set(pc[2]) if pc else set())
                    if len(EX[(level, X, cname)]) < 12: EX[(level, X, cname)].append((str(ctx), list(g), W + (sorted(pc[2]) if pc else []), res))
                if passed or fell:
                    rows.append([level, str(ctx), X, cname, ' '.join(g), ' '.join(W + (['+'] + sorted(pc[2]) if pc else [])), f, res, int(passed), int(bool(fell)), int(passed and bool(fell))])
    print(X, 'rescue tested', round(time.time() - t0), 's', flush=True)
    # ---- 5.4 subject groups ----
    for lc in TODO.keys() | {k[1:] for k in SHORT if k[0] == X}:
        level, ctx = lc
        left = SHORT.get((X,) + lc, set()) - RESCUED.get((X, level, ctx), set())
        bysub = collections.defaultdict(set); nosub = 0
        for w in left:
            ss = subjects(X, w)
            if not ss: nosub += 1
            for s_ in ss: bysub[s_].add(w)
        SUB[(level, X)]['words left after 5.3'] += len(left); SUB[(level, X)]['with no subject'] += nosub
        for s_, ws in bysub.items():
            if len(ws) < 2: continue
            passed, res, f = T_.test(level, ctx, sorted(ws))
            SUB[(level, X)]['subject groups tested'] += 1
            if passed:
                SUB[(level, X)]['passed'] += 1
                srows.append([level, str(ctx), X, s_, len(ws), ' '.join(sorted(ws, key=lambda w: -T_.X.F[w])[:30]), f, res])
    print(X, 'subjects done', round(time.time() - t0), 's', flush=True)
    del T_
with open(os.path.join(OUT, 'rescue.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['level', 'context', 'language', 'count', 'group_ja', 'words_counted', 'uses', 'result', 'passes', 'a_word_fell_short', 'rescued'])
    w.writerows(rows)
pickle.dump(dict(RESCUED), gzip.open(os.path.join(OUT, 'rescued.pkl.gz'), 'wb'))
with open(os.path.join(OUT, 'subjects.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['level', 'context', 'language', 'subject', 'words', 'words_most_used', 'uses', 'result'])
    w.writerows(srows)
J = {f'{lv} {X}': {c: dict(v) for c, v in d.items()} for (lv, X), d in S.items()}
J['5.4'] = {f'{lv} {X}': dict(v) for (lv, X), v in SUB.items()}
J['examples'] = {f'{lv} {X} {c}': v for (lv, X, c), v in EX.items()}
json.dump(J, open(os.path.join(OUT, 'step53-54.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('5.3 and 5.4 saved', flush=True)
