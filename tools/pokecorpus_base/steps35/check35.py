"""Checks of steps 3-5 on all of PokéCorpus (task: check the results).
1. Key-rule arithmetic: G2 and Log Ratio of K1 and K2 recomputed one word at a time (the trial's scalar functions)
   for 400 random words per language, and the pile worked out again from K1, K2, L3.
2. Lockwords: L3 recomputed one word at a time (the trial's scalar lockword) for 300 random words per language.
3. Totals: the words of step3_<lang>.tsv against the tokens counted.
4. K5 against the type keyness lists (results5, type-keyness-builders): share of the lists' key words that K5 on the
   base also finds, per type, for English and German.
5. Reprints: 12 random messages left out by the 80 % rule, with the earlier message that kept them out.
Prints a report; writes <BUILD>/steps35/check35.json."""
import os, sys, gzip, pickle, collections, csv, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
import shared
from scipy.stats import beta as _beta
OUT = R.C.p('steps35'); random.seed(1226)
def g2(f1, n1, f2, n2):
    if f1 + f2 == 0: return 0.0
    e1 = n1 * (f1 + f2) / (n1 + n2); e2 = n2 * (f1 + f2) / (n1 + n2)
    s = (f1 * math.log(f1 / e1) if f1 else 0) + (f2 * math.log(f2 / e2) if f2 else 0)
    return 2 * s if f1 / n1 >= f2 / n2 else -2 * s
def lr(f1, n1, f2, n2): return math.log2(((f1 or .5) / n1) / ((f2 or .5) / n2))
def rr_ci(k, K, n, N):
    if K == 0: return (0, math.inf)
    lo = _beta.ppf(.025, k, K - k + 1) if k > 0 else 0.0
    hi = _beta.ppf(.975, k + 1, K - k) if k < K else 1.0
    odds = (N - n) / n
    f = lambda p: (p / (1 - p)) * odds if p < 1 else math.inf
    return (f(lo), f(hi))
def lockword(w, members):
    ntok = {m: sum(c.values()) for m, c in members.items()}; N = sum(ntok.values()); M = len(members)
    tot = sum(c[w] for c in members.values())
    if not tot: return 'cannot'
    e = {m: tot * ntok[m] / N for m in members}
    if sum(x >= 1 for x in e.values()) < M / 2: return 'cannot'
    exp_share = sum(1 - math.exp(-x) for x in e.values()) / M
    if sum(members[m][w] > 0 for m in members) / M < 0.8 * exp_share: return 'not'
    for m in members:
        lo, hi = rr_ci(members[m][w], tot, ntok[m], N)
        if lo <= 0 or hi == math.inf or math.log2(lo) < -0.5 or math.log2(hi) > 0.5: return 'not'
    return 'locked'
PIECES = {}
def pieces(L):
    """the pieces of shared.py, cut again here"""
    if L not in PIECES:
        d = pickle.load(gzip.open(os.path.join(OUT, f'corpus_{L}.pkl.gz'))); text = {}; had = set()
        for uid, gi, k, u, s, ty, ws, kept in d['recs']:
            g = d['games'][gi]; m = shared.FAM.get(g, g)
            if g in shared.OUT_ or k not in R.STORY or (m, tuple(ws)) in had: continue
            had.add((m, tuple(ws))); text.setdefault(m, []).extend(ws)
        PIECES[L] = {m: [set(t[i:i + 200]) for i in range(0, len(t) - 199, 200)] for m, t in text.items()}
    return PIECES[L]
def shared_word(w, L):
    ws = {'battle', 'fight'} if L == 'en' and w in ('battle', 'fight') else {w}
    P = pieces(L); n = {m: len(p) for m, p in P.items()}; x = {m: sum(1 for s in p if ws & s) for m, p in P.items()}
    rate = lambda a, b: -math.log(1 - (a + .5) / (b + 1))
    def lower(a, b, ref):
        p = (a + .5) / (b + 1); l = rate(a, b); return math.log2(l / ref) + 1.96 * math.sqrt(p / ((1 - p) * b)) / l / math.log(2) < -.5
    def judged(ref): return sum(lower((1 - math.exp(-ref / 4)) * n[m], n[m], ref) for m in P) >= len(P) / 2
    if not judged(rate(sum(x.values()), sum(n.values()))): return 'cannot'
    r = sorted(rate(x[m], n[m]) for m in P); h = len(r) // 2; mid = r[h] if len(r) % 2 else (r[h - 1] + r[h]) / 2
    return 'locked' if judged(mid) and all(x.values()) and sum(lower(x[m], n[m], mid) for m in P) <= 2 else 'not'
REP = {}
for L in ('ja', 'en', 'fr', 'de'):
    X = R.Lang(L); rep = collections.Counter(); bad = []
    rows = list(csv.DictReader(open(os.path.join(OUT, f'step3_{L}.tsv'), encoding='utf-8'), delimiter='\t'))
    # 3. totals
    rep['words in step3 table'] = len(rows); rep['tokens counted (N)'] = X.N
    rep['tokens of the table words'] = sum(int(r['count']) for r in rows)
    rep['N equals the sum of all counted words'] = int(X.N == sum(X.F.values()))
    # 1. arithmetic
    for r in random.sample(rows, min(400, len(rows))):
        w = r['word']; f = X.F[w]; u = len(X.U[w])
        gc = X.gcrate(w); gc = None if gc != gc else gc * R.NREF / 1e6
        k1 = 'cannot' if (f < 2 or u < 2 or gc is None) else ('key' if g2(f, X.N, gc, R.NREF) >= 15.13 and lr(f, X.N, gc, R.NREF) >= 1 else 'not')
        o = X.O[w]
        k2 = 'cannot' if (f < 2 or u < 2) else ('key' if g2(f, X.N, o, X.NO) >= 15.13 and lr(f, X.N, o, X.NO) >= 1 else 'not')
        p = ('franchise lockword' if r['L3'] == 'locked' else 'franchise keyword' if 'key' in (k1, k2)
             else 'rare' if (k1, k2, r['L3']) == ('cannot', 'cannot', 'cannot') else 'ordinary')
        rep['arithmetic rows checked'] += 1
        if (k1, k2, p, f, u) != (r['K1'], r['K2'], r['pile'], int(r['count']), int(r['users'])): bad.append((w, (k1, k2, p, f, u), (r['K1'], r['K2'], r['pile'], r['count'], r['users'])))
    # 2. lockwords
    for r in random.sample(rows, min(300, len(rows))) + [r for r in rows if r['L3'] != 'cannot']:
        rep['L3 rows checked'] += 1
        s = shared_word(r['word'], L)
        if s != r['L3']: bad.append(('L3', r['word'], s, r['L3']))
    rep['mismatches'] = len(bad)
    REP[L] = {'counts': dict(rep), 'mismatches': bad[:20]}
    # 4. K5 against results5
    if L in ('en', 'de'):
        agree = {}
        for kind, pre in (('dex', 'DEX'), ('move', 'MOVE')):
            for T in R.TYPES:
                p5 = f'/home/claude/types/results5/{pre}_{T}/{L}.tsv'
                if not os.path.exists(p5): continue
                old = {r[0] for r in list(csv.reader(open(p5, encoding='utf-8'), delimiter='\t'))[2:] if r[9] == '1' and r[2] == '0'}
                k5 = X.k5(kind, T); new = {w for w in k5.users if k5.word(w)[0] == 'key'}
                agree[f'{kind} {T}'] = (len(old), len(new), len(old & new))
        tot = [sum(v[i] for v in agree.values()) for i in range(3)]
        REP[L]['K5 vs type keyness lists (old key, new key, both)'] = {'all types': tot, 'per type': agree}
    print(L, json.dumps(REP[L], ensure_ascii=False)[:900], flush=True)
    del X
# 5. reprints left out by the 80 % rule (English)
d = pickle.load(gzip.open(R.C.p('steps35', 'corpus_en.pkl.gz')))
GROUP = pickle.load(gzip.open(R.C.p('reprints', 'groups.pkl.gz')))
kept_by_group = collections.defaultdict(list); out80 = []
seen = set()
for uid, gi, k, u, s, ty, ws, kept in d['recs']:
    first = GROUP.get(uid, (None, uid))[1]
    if kept: kept_by_group[first].append((uid, ws)); seen.add(ws)
    elif ws not in seen and len(set(ws)) >= 5: out80.append((uid, first, ws))
ex = []
for uid, first, ws in random.sample(out80, min(12, len(out80))):
    best = max(kept_by_group[first], key=lambda x: len(set(x[1]) & set(ws)) / max(len(set(x[1])), len(set(ws))), default=None)
    if best: ex.append((uid, ' '.join(ws)[:160], best[0], ' '.join(best[1])[:160], round(len(set(best[1]) & set(ws)) / max(len(set(best[1])), len(set(ws))), 2)))
REP['reprint examples (en)'] = ex
for e in ex: print(e)
json.dump(REP, open(os.path.join(OUT, 'check35.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
