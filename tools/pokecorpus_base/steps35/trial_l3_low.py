"""Trial, 12-29: which words does the whole franchise share? Only a member that uses the word clearly LESS counts against it (user: "I'm kind of confused why
Sword and Shield gets set apart, simply because it uses it more often."). Every member has the word; the yardstick is the median member's rate, so that one
game with very many uses does not make the others look low; a member is low when the whole 95 % margin of its rate lies below 2^-0.5 of the median.
200-word pieces. Not part of the method. Usage: trial_l3_low.py"""
import csv, numpy as np
import trial_l3 as T, trial_l3_spread as S, runs as R
def run(L):
    X0 = R.Lang(L); P, _ = S.pieces(T.load(L), 200); k = {r['word']: (r['K1'], r['K2']) for r in csv.DictReader(open(T.B + f'step3_{L}.tsv', encoding='utf-8'), delimiter='\t')}
    words = sorted(w for w in X0.F if X0.content(w)); ns, n, X, lr, st = S.test(P, words)
    p = (X + .5) / (n + 1); l = -np.log(1 - p); se = np.sqrt(p / ((1 - p) * n * l * l)) / np.log(2); med = np.median(l, 1)[:, None]; r = np.log2(l / med)
    return ns, words, X, n, r, r + 1.96 * se < -.5, r - 1.96 * se > .5, (st == -1).sum(1), np.array([k[w] == ('key', 'key') for w in words])
if __name__ == '__main__':
    for L in ('ja', 'en', 'fr', 'de'):
        ns, W, X, n, r, low, high, old, both = run(L); al = (X > 0).all(1); lo = low.sum(1); tot = X.sum(1)
        a = al & (old <= 3) & both; print(L, 'before', int(a.sum()), {f'at most {t} low': int((al & (lo <= t) & both).sum()) for t in (0, 1, 2, 3)})
        b = al & (lo <= 1) & both; f = lambda m: ', '.join(W[i] for i in sorted(np.where(m)[0], key=lambda i: -tot[i])[:45])
        print('  gained (at most 1 low):', int((b & ~a).sum()), f(b & ~a)); print('  lost:', int((a & ~b).sum()), f(a & ~b)); print('  key, in every member, 2+ low:', f(al & both & (lo > 1)))
        for w in {'en': 'champion gym catch trade pokédex badge contest rocket trainer battle pokémon evolve', 'fr': 'dresseur arène', 'de': 'pokémon trainer arena', 'ja': 'ポケモン トレーナー'}[L].split():
            i = W.index(w); g = lambda m: [(ns[j][:12], round(2 ** float(r[i, j]), 2)) for j in np.where(m[i])[0]]; print('    ', w, 'low', g(low), 'high', g(high))
