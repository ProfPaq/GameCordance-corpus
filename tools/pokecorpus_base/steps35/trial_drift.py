"""Trial, 12-29, of the drift part of step 8 on the shared words of step 3 (L3) that are key (K1 or K2).
A word against its translations (step 5.1, forward or back 20 % or more, content words): the strongest of the single translations and all of them joined.
Drift in a run (K1 general language, K2 other franchises): one side is key, the other is not, and the Log Ratios lie 1 or more apart.
The gap is split: text = log2 of the uses in Pokémon of one side over the other; reference = the rest (what is usual in the reference text).
  reference   text part under 0.5: both languages use it about equally often in Pokémon;
  counting    text part 0.5 or more, but under 0.5 on the lines both languages have (repeated lines are taken out per language);
  the text differs on both counts; then, by the shares of step 5.1 (of the pair that carries most units):
  lumped      the translated word is used more and mostly stands for other original words (back under 50 %): step 9;
  split       the original word is used more and mostly gets other translations (forward under 50 %): step 9;
  text        neither: the two stand for each other and still differ in use.
Words with no translation of 20 % cannot be paired. Output trial_drift.pkl. Not part of the method."""
import os, csv, gzip, pickle, math, collections
import runs as R, shared as H
C = R.C; TL = ('en', 'fr', 'de'); OUT = C.p('steps35'); rd = lambda f: csv.DictReader(open(os.path.join(OUT, f), encoding='utf-8'), delimiter='\t')
X = {L: R.Lang(L) for L in ('ja',) + TL}; S3 = {L: {r['word']: r for r in rd(f'step3_{L}.tsv')} for L in X}
nom = lambda L, w: w in S3[L] and S3[L][w]['L3'] == 'locked' and 'key' in (S3[L][w]['K1'], S3[L][w]['K2'])
F = {L: collections.defaultdict(list) for L in TL}; B = {L: collections.defaultdict(list) for L in TL}; SRC = {L: collections.defaultdict(list) for L in TL}
M = pickle.load(gzip.open(os.path.join(OUT, 'mirrors.pkl.gz')))
for L in TL:
    for (w, t), (n, f, b, _) in M['PAIR'][L].items():
        if not (X[L].content(t) and X['ja'].content(w)): continue
        F[L][w].append(t); SRC[L][t].append((w, f, b))
        if b >= .2: B[L][t].append(w)
def stat(L, ws, run):
    x = X[L]; c = sum(x.F[w] for w in ws); N = x.N
    if run == 'K1': g = sum(x.gcrate(w) for w in ws); n = R.NREF; o = g * n / 1e6
    else: o = sum(x.O[w] for w in ws); n = x.NO
    if not c: return -9., False, c
    lr = math.log2((c / N) / ((o or .5) / n)); e1 = N * (c + o) / (N + n); e2 = n * (c + o) / (N + n)
    g2 = 2 * (c * math.log(c / e1) + (o * math.log(o / e2) if o else 0)); return lr, lr >= 1 and g2 >= 15.13, c
# uses on the lines both languages have: kept in Japanese, translation of its own
RJ = {u: ws for u, gi, k, un, s, ty, ws, kept in pickle.load(gzip.open(C.p('steps35', 'corpus_ja.pkl.gz')))['recs'] if kept and k in R.STORY}
PC = {}
for L in TL:
    a, b = collections.Counter(), collections.Counter()
    for u, gi, k, un, s, ty, ws, kept in pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))['recs']:
        if u in RJ: a.update(RJ[u]); b.update(ws)
    PC[L] = (a, b)
LAB = {L: collections.defaultdict(collections.Counter) for L in TL}; EX = {L: collections.defaultdict(list) for L in TL}; TOT = {L: collections.Counter() for L in TL}
rows = []; pair = collections.Counter()
def test(way, L, w):
    a, bs, La, Lb = ((w, F[L].get(w), 'ja', L) if way == 'from ja' else (w, B[L].get(w), L, 'ja'))
    if not bs: pair[way, L, 'no pair'] += 1; return
    pair[way, L, 'pair'] += 1
    for run in ('K1', 'K2'):
        x = stat(La, [a], run); ys = [([t], stat(Lb, [t], run)) for t in bs] + ([(bs, stat(Lb, bs, run))] if len(bs) > 1 else [])
        y = max(ys, key=lambda q: q[1][0]) if x[1] else max(ys, key=lambda q: q[1][2])
        gap = x[0] - y[1][0]
        if x[1] == y[1][1]: pair[way, L, run, 'agree' if abs(gap) < 1 or not x[1] else 'both key, 1 or more apart'] += 1; continue
        if abs(gap) < 1: pair[way, L, run, 'differ, under 1 apart'] += 1; continue
        s = 1 if gap > 0 else -1; text = s * math.log2(x[2] / y[1][2])
        pa, pb = PC[L] if way == 'from ja' else PC[L][::-1]; ca, cb = pa[a], sum(pb[t] for t in y[0]); par = s * math.log2(max(ca, .5) / max(cb, .5))
        if way == 'from ja': fb = max((q for t in y[0] for q in SRC[L][t] if q[0] == a), key=lambda q: q[1])
        else: fb = max((q for q in SRC[L][a] if q[0] in y[0]), key=lambda q: q[1])
        trmore = (s < 0) == (way == 'from ja')
        kind = 'reference' if text < .5 else 'counting' if par < .5 else 'lumped' if trmore and fb[2] < .5 else 'split' if not trmore and fb[1] < .5 else 'text'; pair[way, L, run, kind] += 1
        rows.append([way, L, run, a, y[0], 'original side' if (s > 0) == (way == 'from ja') else 'translation side', round(x[0], 2), round(y[1][0], 2), x[2], y[1][2], ca, cb, round(text, 2), round(par, 2), fb[1], fb[2], kind])
for w in S3['ja']:
    if nom('ja', w):
        for L in TL: test('from ja', L, w)
for L in TL:
    for t in S3[L]:
        if nom(L, t): test('from tr', L, t)
if __name__ == '__main__':
    pickle.dump({'rows': rows, 'pair': pair, 'SRC': {L: dict(SRC[L]) for L in TL}}, open(os.path.join(OUT, 'trial_drift.pkl'), 'wb'))
    for k, v in sorted(pair.items()): print(k, v)
    for r in rows:
        if r[-1] != 'reference': print(*r)
