"""Word-align Japanese with English, French and German (12-21 trial): eflomal (Östling & Tiedemann) in both directions,
symmetrised with grow-diag-final-and. Output: align/links_ja-<lang>.pkl = {line id: [(ja index, target index), ...]}."""
import sys, pickle, os, time
import eflomal
TGT = sys.argv[1]
ja = pickle.load(open('/home/claude/types/align/ja.pkl', 'rb'))
tg = pickle.load(open(f'/home/claude/types/align/{TGT}.pkl', 'rb'))
Q = sorted(set(ja) & set(tg))
enc = lambda seq: ' '.join(w.replace(' ', '_') for w in seq) if seq else '∅'
src = [enc(ja[q]) for q in Q]
trg = [enc(tg[q]) for q in Q]
fwd_f, rev_f = f'/tmp/al_{TGT}.fwd', f'/tmp/al_{TGT}.rev'
t0 = time.time()
eflomal.Aligner().align(src, trg, links_filename_fwd=fwd_f, links_filename_rev=rev_f, quiet=True)
print(TGT, 'aligned in', round(time.time() - t0), 's')
def read(fn):
    return [{tuple(map(int, p.split('-'))) for p in l.split()} for l in open(fn)]
F, R = read(fwd_f), read(rev_f)
assert len(F) == len(R) == len(Q)
NB = [(-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
def gdfa(f, r):
    A = set(f & r); U = f | r
    S = {i for i, j in A}; T = {j for i, j in A}
    grew = True
    while grew:
        grew = False
        for (i, j) in sorted(A):
            for di, dj in NB:
                p = (i + di, j + dj)
                if p in U and p not in A and (p[0] not in S or p[1] not in T):
                    A.add(p); S.add(p[0]); T.add(p[1]); grew = True
    for p in sorted(U):
        if p not in A and p[0] not in S and p[1] not in T:
            A.add(p); S.add(p[0]); T.add(p[1])
    return sorted(A)
links, bad = {}, 0
for q, f, r in zip(Q, F, R):
    n, m = len(ja[q]), len(tg[q])
    a = [(i, j) for i, j in gdfa(f, r) if i < n and j < m]
    bad += len(f | r) - len({p for p in f | r if p[0] < max(n, 1) and p[1] < max(m, 1)})
    links[q] = a
pickle.dump(links, open(f'/home/claude/types/align/links_ja-{TGT}.pkl', 'wb'))
print(TGT, len(links), 'lines; out-of-range links', bad)
