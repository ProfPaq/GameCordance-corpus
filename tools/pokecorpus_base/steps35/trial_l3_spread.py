"""Trial, 12-29: the lockword test over the main-series games, counting the pieces of a game's text that have the word instead of its uses.
Script files are of very different length from game to game, so the text of each member (trial_l3.py: full text, families, a repeated line
once) is cut, in the order of the files, into pieces of the same length. The share p of pieces with the word stands for the rate -ln(1-p);
a member matches when the 95 % margin of the Log Ratio against the other members lies within -0.5 to +0.5. Not part of the method.
Usage: trial_l3_spread.py"""
import csv, collections
import numpy as np
import trial_l3 as T, runs as R
SHOW = dict(ja=['トレーナー', 'モンスターボール〈item〉', '博士', '進化', 'ポケモン', 'バトル', '勝負'], en=['trainer', 'poké ball〈item〉', 'professor', 'evolve', 'evolution', 'pokémon', 'battle'],
            fr=['dresseur', 'poké ball〈item〉', 'professeur', 'évoluer', 'évolution', 'pokémon', 'combat'], de=['trainer', 'poké ball〈item〉', 'professor', 'entwickeln', 'entwicklung', 'pokémon', 'kampf'])
def pieces(d, size):
    seen = collections.defaultdict(set); buf = collections.defaultdict(list); out = collections.defaultdict(list); units = collections.defaultdict(collections.Counter)
    for uid, gi, k, u, s, ty, ws, kept in d['recs']:
        g = d['games'][gi]
        if k not in R.STORY or g in T.OUT_: continue
        m = T.FAM.get(g, g); t = tuple(ws)
        if t in seen[m]: continue
        seen[m].add(t); units[m][u] += len(ws)
        for w in ws:
            buf[m].append(w)
            if len(buf[m]) == size: out[m].append(set(buf[m])); buf[m] = []
    return out, units
def test(P, words):
    ns = sorted(P); n = np.array([len(P[m]) for m in ns], float); C = [collections.Counter(w for s in P[m] for w in s) for m in ns]
    X = np.array([[c.get(w, 0) for c in C] for w in words], float); Xr = X.sum(1)[:, None] - X; nr = n.sum() - n
    def lam(x, k):
        p = (x + .5) / (k + 1); l = -np.log(1 - p); return l, p / ((1 - p) * k * l * l)
    a, va = lam(X, n); b, vb = lam(Xr, nr); lr = np.log2(a / b); e = 1.96 * np.sqrt(va + vb) / np.log(2)
    st = np.where((lr - e >= -.5) & (lr + e <= .5), 1, np.where((lr - e > .5) | (lr + e < -.5), -1, 0))
    return ns, n, X, lr, st
if __name__ == '__main__':
    for L in ('ja', 'en', 'fr', 'de'):
        X0 = R.Lang(L); d = T.load(L); words = sorted(w for w in X0.F if X0.content(w)); extra = [w for w in SHOW[L] if w not in words]; words += extra
        k1 = {r['word'] for r in csv.DictReader(open(T.B + f'step3_{L}.tsv', encoding='utf-8'), delimiter='\t') if 'key' in (r['K1'], r['K2'])}
        for size in (200, 500, 1000):
            P, units = pieces(d, size)
            if size == 200: print('=====', L, 'median / largest script unit in words:', {m: (int(np.median(list(u.values()))), max(u.values())) for m, u in units.items()})
            ns, n, X, lr, st = test(P, words); inn = (st == 1).mean(1); dif = (st == -1).sum(1); tot = X.sum(1); enough = tot / n.sum() * n.min() >= 1
            print('--', L, size, 'pieces', int(n.sum()), '| words expected in a piece of every member', int(enough.sum()), '| match in all', int((inn == 1).sum()), '90%', int((inn >= .9).sum()), '80%', int((inn >= .8).sum()), '2/3', int((inn >= 2 / 3).sum()),
                  '| word-member results: match', f'{(st[enough] == 1).mean():.0%}', 'undecided', f'{(st[enough] == 0).mean():.0%}', 'different', f'{(st[enough] == -1).mean():.0%}')
            for t in (.8, 2 / 3):
                s = sorted(np.where(inn >= t)[0], key=lambda i: -tot[i]); print('   ', round(t, 2), ', '.join(words[i] + ('*' if words[i] in k1 else '') for i in s))
            for w in SHOW[L]:
                i = words.index(w); print('   ', w, f'match {int((st[i] == 1).sum())} different {dif[i]} of {len(ns)}:', ' '.join(f"{m[:9]} {X[i, j] / n[j]:.0%}({2 ** lr[i, j]:.2f}{'=' if st[i, j] == 1 else '!' if st[i, j] == -1 else '?'})" for j, m in enumerate(ns)))
