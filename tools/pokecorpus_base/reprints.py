"""Reprint groups: lines that repeat an earlier line, across all games (method, "Members big enough to judge": a reprint
belongs to the game that first wrote it; type keyness 12-19: words overlapping by at least 80 %).

Two lines are one text when their sets of Japanese words (the tokenizer's forms, joined names included) overlap by at
least 80 % of the larger set (|A & B| / max(|A|, |B|) >= 0.8, as rebuild.py and shuffle_test.py measure it), or are
the same sequence of words. Lines with fewer than 5 different words join only by being the same sequence. Candidates
come from MinHash (48 hashes, 16 bands of 3); every candidate pair is checked exactly. Lines without Japanese join by
their English words in the same way, and so do lines whose Japanese file holds another language (langid.py). Groups are the connected sets of such pairs. The first line of a group is the one
of the earliest game in release order (config.ORDER), then the first in the game's files.
Output build/reprints/groups.pkl.gz: {uid: (group, first uid of the group)}; build/manifest/reprints.tsv: counts."""
import os, gzip, pickle, collections, csv, hashlib
import numpy as np
import config as C
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
order, seqhash = [], []
uniq = {'ja': {}, 'en': {}}   # distinct word set (5 words or more) -> first line index
setof = {'ja': [], 'en': []}  # (line index, set id) for lines with 5 words or more
for gi, g in enumerate(games):
    T = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    JS = {u: v[1] for u, v in pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz'))).items()}
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        r = T.get(uid)
        if not r: continue
        lang = None
        if r.get('ja') and C.ja_usable(LG.get(uid), JS.get(uid, '')): lang = 'ja'
        elif r.get('en'): lang = 'en'
        if not lang: continue
        k = len(order); order.append(uid)
        seq = tuple(x[1] for x in r[lang])
        seqhash.append(hashlib.md5((lang + '\x00' + '\x01'.join(seq)).encode('utf-8')).digest())
        s_ = frozenset(seq)
        if len(s_) >= 5:
            sid = uniq[lang].setdefault(s_, len(uniq[lang]))
            setof[lang].append((k, sid))
    del T
N = len(order)
parent = np.arange(N)
def find(x):
    root = x
    while parent[root] != root: root = parent[root]
    while parent[x] != root: parent[x], x = root, parent[x]
    return root
def union(a, b):
    a, b = find(a), find(b)
    if a != b: parent[max(a, b)] = min(a, b)
first = {}
for k, h in enumerate(seqhash):
    if h in first: union(first[h], k)
    else: first[h] = k
del first, seqhash
print('lines', N, 'after exact', len({find(k) for k in range(N)}), flush=True)
P = (1 << 31) - 1
rng = np.random.default_rng(1225)
A = rng.integers(1, P, 48, dtype=np.int64); B = rng.integers(0, P, 48, dtype=np.int64)
for lang in ('ja', 'en'):
    items = [None] * len(uniq[lang])
    for s_, sid in uniq[lang].items(): items[sid] = s_
    if not items: continue
    rep = {}
    for k, sid in setof[lang]:
        if sid in rep: union(rep[sid], k)
        else: rep[sid] = k
    vid = {}
    flat, offs = [], []
    for s_ in items:
        offs.append(len(flat)); flat += [vid.setdefault(w, len(vid)) for w in s_]
    E = np.array(flat, dtype=np.int64); O = np.array(offs, dtype=np.int64); del flat, offs
    H = np.empty((len(items), 48), dtype=np.int64)
    for j in range(48):
        H[:, j] = np.minimum.reduceat((A[j] * E + B[j]) % P, O)
    del E, O
    ncand = njoin = 0
    for band in range(16):
        bk = collections.defaultdict(list)
        sub = H[:, band * 3:(band + 1) * 3]
        keys = (sub[:, 0] * 1000003 + sub[:, 1]) * 1000003 + sub[:, 2]
        for i, kk in enumerate(keys.tolist()): bk[kk].append(i)
        for mem in bk.values():
            if len(mem) < 2: continue
            mem = mem[:400]
            for x in range(len(mem)):
                rx_ = rep[mem[x]]
                for y in range(x + 1, len(mem)):
                    ry = rep[mem[y]]
                    if find(rx_) == find(ry): continue
                    ncand += 1
                    a, b = items[mem[x]], items[mem[y]]
                    if len(a & b) / max(len(a), len(b)) >= 0.8: union(rx_, ry); njoin += 1
        del bk
    print(lang, 'distinct sets', len(items), 'candidate pairs checked', ncand, 'joined', njoin, flush=True)
    del H, items
roots = collections.defaultdict(list)
for k in range(N): roots[int(find(k))].append(k)
out = {}
for r, ks in roots.items():
    ks.sort()
    for k in ks: out[order[k]] = (r, order[ks[0]])
with gzip.open(C.p('reprints', 'groups.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
sizes = collections.Counter(len(v) for v in roots.values())
with open(C.p('manifest', 'reprints.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['group size', 'groups'])
    for n, c in sorted(sizes.items()): w.writerow([n, c])
print('lines', N, 'groups', len(roots), 'lines in groups of 2 or more', sum(n * c for n, c in sizes.items() if n > 1), flush=True)
