"""The links of repeated words (notwords.py, "repeat"; new, 12-27) moved to the words they repeat: a message of XD that holds one line
twelve times was aligned as it stands, so a word of the first copy can be linked to a word of the ninth. Run after lemmatize.py and
ja_fixes.py, whose forms/<lang>/_repeats.pkl it reads. The links as eflomal gave them are kept in align/_as_aligned.pkl, and a second
run starts from them."""
import os, gzip, pickle
import numpy as np
import config as C
REP = {}
for L in ('ja', 'en', 'fr', 'de'): REP[L] = pickle.load(open(C.p('forms', L, '_repeats.pkl'), 'rb'))
KEPT = C.p('align', '_as_aligned.pkl')
old = pickle.load(open(KEPT, 'rb')) if os.path.exists(KEPT) else {}
for pair in ('ja-en', 'ja-fr', 'ja-de', 'ja-ko', 'en-fr', 'en-de', 'fr-de'):
    q = C.p('align', f'{pair}.pkl.gz'); a, b = pair.split('-')
    ra, rb = REP.get(a, {}), REP.get(b, {})
    A = pickle.load(gzip.open(q)); O = old.setdefault(pair, {}); n = m = 0
    for u, x in O.items(): A[u] = x
    for u in set(ra) | set(rb):
        x = A.get(u)
        if x is None or not len(x): continue
        O[u] = x; ma, mb = ra.get(u, {}), rb.get(u, {})
        ps = {(ma.get(int(i), int(i)), mb.get(int(j), int(j))) for i, j in x}
        ps = sorted(p for p in ps if None not in p)
        A[u] = np.array(ps, dtype=x.dtype).reshape(-1, 2); n += 1; m += len(x) - len(ps)
    with gzip.open(q + '.tmp', 'wb', compresslevel=3) as fh: pickle.dump(A, fh, protocol=5)
    os.replace(q + '.tmp', q); print(pair, 'messages', n, 'links dropped or merged', m, flush=True); del A
with open(KEPT, 'wb') as fh: pickle.dump(old, fh, protocol=5)
