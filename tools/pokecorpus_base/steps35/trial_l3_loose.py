"""Trial, 12-29: the lockword test over the games without asking for proof: every member has the word, and at most one member in five differs for
certain (200-word pieces, trial_l3_spread.py). Not part of the method. Usage: trial_l3_loose.py [member to leave in, for comparison]"""
import sys, csv
import numpy as np
import trial_l3 as T, trial_l3_spread as S, runs as R
def run(L, back=()):
    keep = set(T.OUT_); T.OUT_ -= set(back)
    X0 = R.Lang(L); P, _ = S.pieces(T.load(L), 200); T.OUT_ |= keep
    k = {r['word']: (r['K1'], r['K2']) for r in csv.DictReader(open(T.B + f'step3_{L}.tsv', encoding='utf-8'), delimiter='\t')}
    words = sorted(w for w in X0.F if X0.content(w)); ns, n, X, lr, st = S.test(P, words)
    al = (X > 0).all(1); d = (st == -1).sum(1); ok = al & (d <= len(ns) / 5 + 1e-9); both = np.array([k[w] == ('key', 'key') for w in words]); tot = X.sum(1); proof = (st == 1).mean(1) >= .8
    return ns, words, al, d, ok, both, tot, st, lr, proof
if __name__ == '__main__':
    for L in ('ja', 'en', 'fr', 'de'):
        a = run(L, ('LegendsZA',)); b = run(L); print(L, 'members', len(a[0]), '->', len(b[0]))
        for nm, r in (('with Z-A', a), ('without', b)): print('  ', nm, 'in every member', int(r[2].sum()), 'pass', int(r[4].sum()), 'key both', int((r[4] & r[5]).sum()), 'proven 80%', int(r[9].sum()), '| at most 3 differ', int((r[2] & (r[3] <= 3)).sum()), int((r[2] & (r[3] <= 3) & r[5]).sum()))
        g = lambda r: {r[1][i]: r[6][i] for i in np.where(r[4] & r[5])[0]}; x, y = g(a), g(b)
        f = lambda s, t: ', '.join(sorted(s, key=lambda w: -t[w])[:40]); print('   gained', len(y.keys() - x.keys()), f(y.keys() - x.keys(), y)); print('   lost', len(x.keys() - y.keys()), f(x.keys() - y.keys(), x))
        i = sorted(np.where(b[2] & b[5] & ~b[4])[0], key=lambda i: -b[6][i]); print('   in every member, more differ:', len(i), ', '.join(f'{b[1][q]}({b[3][q]})' for q in i[:40])); w = b[1]
        for q in {'en': 'trainer battle professor evolve catch gym trade champion pokédex badge contest', 'fr': 'dresseur arène', 'de': 'trainer arena', 'ja': 'トレーナー 勝負 進化 博士'}[L].split():
            j = w.index(q); print('     ', q, 'all' if b[2][j] else 'not in all', int(b[3][j]), [(b[0][m][:12], round(2 ** float(b[8][j, m]), 2)) for m in np.where(b[7][j] == -1)[0]])
