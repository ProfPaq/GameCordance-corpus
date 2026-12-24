"""Translation pairs from the word alignments (12-21 trial).
pairs[L][(J, T)] = set of units (evolution line or move) with a line where Japanese J is aligned to word T.
uJ[J], uT[L][T] = units where the word occurs at all. Saved to align/pairtab.pkl."""
import sys, pickle, collections
sys.path.insert(0, '/home/claude/types')
import _base; exec(_base.load('en'))
U = lambda q: doc(q) if is_dex(q) else unit(q)
ja = pickle.load(open('/home/claude/types/align/ja.pkl', 'rb'))
S = {L: pickle.load(open(f'/home/claude/types/align/{L}.pkl', 'rb')) for L in ('en', 'fr', 'de')}
LK = {L: pickle.load(open(f'/home/claude/types/align/links_ja-{L}.pkl', 'rb')) for L in ('en', 'fr', 'de')}
uJ = collections.defaultdict(set)
for q, seq in ja.items():
    for w in seq: uJ[w].add(U(q))
uT = {L: collections.defaultdict(set) for L in S}
pairs = {L: collections.defaultdict(set) for L in S}
occ = {L: collections.defaultdict(list) for L in S}     # (q, j) -> Japanese words aligned to target position j
for L in S:
    for q, seq in S[L].items():
        for w in seq: uT[L][w].add(U(q))
    for q, links in LK[L].items():
        for i, j in links:
            pairs[L][(ja[q][i], S[L][q][j])].add(U(q))
            occ[L][(q, j)].append(ja[q][i])
unit_of = {q: U(q) for q in ja}
pickle.dump({'uJ': dict(uJ), 'uT': {L: dict(v) for L, v in uT.items()}, 'pairs': {L: dict(v) for L, v in pairs.items()},
             'occ': {L: dict(v) for L, v in occ.items()}, 'unit_of': unit_of,
             'qtypes': {q: sorted(qtypes[q]) for q in ja if q in qtypes}},
            open('/home/claude/types/align/pairtab.pkl', 'wb'))
print('pairs', {L: len(v) for L, v in pairs.items()}, 'Japanese words', len(uJ))
