"""Shuffle test and split test for the type keyness lists (user 12-20: "Yes please." to Claude's plan).

Shuffle test: the type labels of the counting units (evolution families for Pokedex lists, moves for move lists)
are shuffled NSHUF times per list. A shuffled label means nothing, so every word on a shuffled list is there by
luck. Counted at each strictness of the luck check: a word passes at level L when its one-sided binomial p-value
(the test behind the conservative Log Ratio, Evert 2022) is below L. Level 1.0 = no luck check.
Split test: the study units and the reference units are each split into random halves NSPLIT times; a list is
built from each half (same rules) and the words both halves keep are counted.

Two counting methods, same lists and references as rebuild4.py (families) and rebuild4t.py (uses):
  fam = each family or move counts once per word; use = weighted word counts (reprint fractions, a move's
  descriptions together count once). Both: word used by >= MINT families/moves of the list (2 for pairs),
  Log Ratio >= 1. Run with PYTHONHASHSEED=0 (canonical line ids)."""
import sys, os, csv, json, collections, pickle, time, zlib
import numpy as np
from scipy.special import betainc
sys.path.insert(0, '/home/claude/profpaq/gamecordance-corpus/tools/keyness')
import freq as F
os.chdir('/home/claude/types')
sys.path.insert(0, '/home/claude/types')
import lemmatize_freq as LM

TYPES = ['Normal','Fire','Water','Grass','Electric','Ice','Fighting','Poison','Ground','Flying','Psychic','Bug','Rock','Ghost','Dragon','Dark','Steel','Fairy']
CHANGED = {2, 16, 28, 44, 174, 186, 204, 236}
NULL = {'', '%null%', '[NULL]'}
LEVELS = [1.0, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6]
NSHUF, NSPLIT, BATCH = 1000, 100, 250
OUT = '/home/claude/types/shuffle_out'
os.makedirs(OUT, exist_ok=True)
LANG = sys.argv[1]
STRAT = len(sys.argv) > 2 and sys.argv[2] == 'strat'   # text-matched shuffle: labels shuffled only among units with a similar amount of text (10 bands by distinct words)

lines = {}; qtypes = collections.defaultdict(set)
for t in TYPES:
    d = f'corpus_types/{t}'
    cols = {l: open(f'{d}/{l}_text.txt', encoding='utf-8').read().split('\n') for l in ['qid','en','fr','de','ja']}
    seen = collections.Counter()
    for i, q in enumerate(cols['qid']):
        q = q.strip()
        if not q: continue
        txt = tuple(cols[l][i].strip() for l in ['en','fr','de','ja'])
        base = (q.rsplit('_', 1)[0],) + txt
        k = seen[base]; seen[base] += 1
        cid = f'{q.rsplit("_", 1)[0]}#{abs(hash(base)) % 10**12}#{k}'
        qtypes[cid].add(t)
        lines.setdefault(cid, dict(zip(['en','fr','de','ja'], txt)))

def unit(q): return q.split('.')[0]
def is_dex(q): return q.startswith('dex')
def is_move(q): return q.startswith('move')
def num(q): return int(unit(q).split('-')[1])
_EV = {int(r['id']): r['evolution_chain_id'] for r in csv.DictReader(open('/home/claude/pokeapi/data/v2/csv/pokemon_species.csv'))}
def doc(q): return 'line-' + _EV[num(q)] if is_dex(q) else unit(q)

tagger = None
def toks(text, lang):
    global tagger
    if lang == 'ja':
        if tagger is None:
            import fugashi; tagger = fugashi.Tagger()
        return list(F.tokens_ja(F.clean(text), tagger, 'lemma', 'katakana'))
    return list(F.tokens_latin(F.clean(text)))

def global_cap(lang):
    num_ = collections.Counter(); den = collections.Counter()
    for g in os.listdir('freq'):
        p = f'freq/{g}/{lang}.tsv'
        if not os.path.exists(p): continue
        for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
            f = int(r['freq']); num_[r['word']] += f * float(r['cap_share'] or 0); den[r['word']] += f
    return {w: num_[w] / den[w] for w in den if den[w]}

def lemma_fn(lang, gcap):
    if lang == 'ja':
        return lambda w: LM.MERGE_JA.get(w, w)
    if lang == 'de':
        import defix
        return lambda w: defix.de_lem(w, gcap)
    FIXL = {'develope':'develop','growe':'grow','swinge':'swing'}
    return lambda w: FIXL.get(LM.lem(w, lang, gcap.get(w, 0) >= 0.5), LM.lem(w, lang, gcap.get(w, 0) >= 0.5))

def prepare(lang):
    cp = f'{OUT}/tok_{lang}.pkl'
    if os.path.exists(cp): return pickle.load(open(cp, 'rb'))
    gcap = global_cap(lang) if lang != 'ja' else {}
    lem = lemma_fn(lang, gcap)
    tw, tc, proper = {}, {}, {}
    for q, v in lines.items():
        if v[lang] in NULL: continue
        c = collections.Counter()
        for (w, pos, pr, cap) in toks(v[lang], lang):
            L = lem(w); c[L] += 1
            if pr: proper[L] = 1
        tc[q] = c; tw[q] = set(c)
    by_unit = collections.defaultdict(list)
    for q in tw:
        if is_dex(q): by_unit[unit(q)].append(q)
    wt = {}
    for u, qs in by_unit.items():
        parent = {q: q for q in qs}
        def find(a):
            while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
            return a
        for i, a_ in enumerate(qs):
            for b_ in qs[i+1:]:
                A_, B_ = tw[a_], tw[b_]
                if A_ and B_ and len(A_ & B_) / max(len(A_), len(B_)) >= 0.8: parent[find(a_)] = find(b_)
        sz = collections.Counter(find(q) for q in qs)
        for q in qs: wt[q] = 1 / sz[find(q)]
    mc = collections.Counter(unit(q) for q in tw if is_move(q))
    for q in tw:
        if is_move(q): wt[q] = 1 / mc[unit(q)]
    pickle.dump((tw, tc, wt, proper), open(cp, 'wb'))
    return tw, tc, wt, proper

PAIRS = json.load(open('pairs.json'))
SETS = {}
for T in TYPES:
    SETS[f'DEX_{T}'] = (lambda q, s, T=T: is_dex(q) and T in s, lambda q, s, T=T: is_dex(q) and T not in s, 3)
    SETS[f'MOVE_{T}'] = (lambda q, s, T=T: is_move(q) and s == {T} and num(q) not in CHANGED,
                         lambda q, s, T=T: is_move(q) and T not in s and num(q) not in CHANGED, 3)
    SETS[f'MONO_{T}'] = (lambda q, s, T=T: is_dex(q) and s == {T}, lambda q, s, T=T: is_dex(q) and T not in s, 3)
for A, B in PAIRS:
    SETS[f'PAIR_{A}_{B}'] = (lambda q, s, A=A, B=B: is_dex(q) and s == {A, B},
                             lambda q, s, A=A, B=B: is_dex(q) and A not in s and B not in s, 2)

def evaluate(Y, Bm, Wm, doclen, MINT):
    """Y: k x D matrix of 0/1 labels (1 = unit in the list's type). Returns per method the candidate
    (row, word) pairs that meet the family minimum and Log Ratio >= 1, with their one-sided p-values."""
    D = Y.shape[1]
    SB = Y.astype(np.float32) @ Bm
    SW = Y @ Wm
    colB = Bm.sum(0, dtype=np.float64)[None, :]; colW = Wm.sum(0)[None, :]
    n1f = Y.sum(1, keepdims=True); n2f = D - n1f
    n1u = (Y @ doclen)[:, None]; n2u = doclen.sum() - n1u
    elig = SB >= MINT
    res = {}
    for meth in ('fam', 'use'):
        if meth == 'fam':
            f1 = SB.astype(np.float64); f2 = colB - f1; n1, n2 = n1f, n2f
        else:
            f1 = SW; f2 = colW - SW; f2[f2 < 1e-6] = 0.0; n1, n2 = n1u, n2u
        a = np.where(f1 > 0, f1, 0.5); b = np.where(f2 > 0, f2, 0.5)
        LR = np.log2((a / n1) / (b / n2))
        ii, jj = np.nonzero(elig & (LR >= 1))
        p0 = (n1 / (n1 + n2))[ii, 0]
        p = betainc(f1[ii, jj], f2[ii, jj] + 1.0, p0)
        res[meth] = (ii, jj, p, LR[ii, jj], f1[ii, jj], f2[ii, jj], n1[:, 0], n2[:, 0])
    return res, SB

def level_counts(ii, p, k, thr):
    return np.array([np.bincount(ii if t >= 1 else ii[p < t], minlength=k) for t in thr])

tw, tc, wt, proper = prepare(LANG)
summary = {}; wrows = []
t0 = time.time()
for name, (ps, pr, MINT) in SETS.items():
    docs = {}
    for q in tw:
        ty = qtypes[q]
        if ps(q, ty): side = 1
        elif pr(q, ty): side = 0
        else: continue
        key = (side, doc(q))
        d = docs.get(key)
        if d is None: d = docs[key] = [set(), collections.Counter()]
        d[0] |= tw[q]; w_ = wt[q]
        for w, k in tc[q].items(): d[1][w] += k * w_
    keys = sorted(docs)
    y = np.array([k[0] for k in keys], dtype=np.float64)
    D = len(keys); n1d = int(y.sum())
    if n1d == 0 or n1d == D: continue
    doclen = np.array([sum(docs[k][1].values()) for k in keys])
    m = len(set().union(*(docs[k][0] for k in keys if k[0] == 1)))
    cur = 0.025 / m                                   # the Bonferroni rule of rebuild4.py: alpha = 0.05/m, two-sided
    thr = LEVELS + [cur]
    dfreq = collections.Counter(w for k in keys for w in docs[k][0])
    vocab = sorted(w for w, c in dfreq.items() if c >= MINT)
    entry = {'n1': n1d, 'n2': D - n1d, 'm': m, 'cur': cur, 'MINT': MINT, 'vocab': len(vocab)}
    if not vocab:
        summary[name] = entry; continue
    idx = {w: i for i, w in enumerate(vocab)}
    Bm = np.zeros((D, len(vocab)), np.float32); Wm = np.zeros((D, len(vocab)), np.float64)
    for i, k in enumerate(keys):
        for w in docs[k][0]:
            j = idx.get(w)
            if j is not None: Bm[i, j] = 1.0
        for w, c in docs[k][1].items():
            j = idx.get(w)
            if j is not None: Wm[i, j] = c
    # real list
    res, SBr = evaluate(y[None, :], Bm, Wm, doclen, MINT)
    for meth, (ii, jj, p, LR, f1, f2, n1, n2) in res.items():
        entry[meth] = {'real': level_counts(ii, p, 1, thr)[:, 0].tolist(), 'n1': float(n1[0]), 'n2': float(n2[0])}
        for j, pp, lr, a, b in zip(jj, p, LR, f1, f2):
            wrows.append([LANG, name, meth, vocab[j], int(SBr[0, j]), round(float(a), 3), round(float(b), 3),
                          round(float(lr), 3), float(pp), proper.get(vocab[j], 0)])
    # shuffle test
    rng = np.random.default_rng(zlib.crc32(f'{name}|{LANG}|{STRAT}'.encode()))
    allc = {meth: [] for meth in res}
    nv = np.array([len(docs[k][0]) for k in keys]); order = np.argsort(nv, kind='stable'); bands = np.array_split(order, 10)
    for b_ in range(NSHUF // BATCH):
        if STRAT:
            Y = np.empty((BATCH, D))
            for bd in bands: Y[:, bd] = rng.permuted(np.tile(y[bd], (BATCH, 1)), axis=1)
        else:
            Y = rng.permuted(np.tile(y, (BATCH, 1)), axis=1)
        rs, _ = evaluate(Y, Bm, Wm, doclen, MINT)
        for meth, (ii, jj, p, *_r) in rs.items():
            allc[meth].append(level_counts(ii, p, BATCH, thr))
    for meth in res:
        C = np.concatenate(allc[meth], axis=1)          # levels x NSHUF
        entry[meth]['shuf_mean'] = C.mean(1).round(4).tolist()
        entry[meth]['shuf_any'] = (C > 0).mean(1).round(4).tolist()
        entry[meth]['shuf_p95'] = np.percentile(C, 95, axis=1).tolist()
    if STRAT:
        summary[name] = entry; print(f'{LANG} strat {name} {time.time() - t0:.0f}s', flush=True); continue
    # split test
    study = np.nonzero(y == 1)[0]; ref = np.nonzero(y == 0)[0]
    sp = {meth: {'size': np.zeros(len(thr)), 'shared': np.zeros(len(thr))} for meth in res}; done = 0
    for s_ in range(NSPLIT):
        a_ = rng.permutation(study); b2 = rng.permutation(ref)
        hA = np.concatenate([a_[:len(a_) // 2], b2[:len(b2) // 2]]); hB = np.concatenate([a_[len(a_) // 2:], b2[len(b2) // 2:]])
        got = []
        for h in (hA, hB):
            yh = y[h]
            if yh.sum() == 0 or yh.sum() == len(yh): got.append(None); continue
            rs, _ = evaluate(yh[None, :], Bm[h], Wm[h], doclen[h], MINT)
            got.append({meth: [set(jj.tolist()) if t >= 1 else set(jj[p < t].tolist()) for t in thr]
                        for meth, (ii, jj, p, *_r) in rs.items()})
        if None in got: continue
        done += 1
        for meth in res:
            for li in range(len(thr)):
                A, Bs = got[0][meth][li], got[1][meth][li]
                sp[meth]['size'][li] += (len(A) + len(Bs)) / 2; sp[meth]['shared'][li] += len(A & Bs)
    for meth in res:
        entry[meth]['split_n'] = done
        entry[meth]['split_size'] = (sp[meth]['size'] / max(done, 1)).round(3).tolist()
        entry[meth]['split_shared'] = (sp[meth]['shared'] / max(done, 1)).round(3).tolist()
    summary[name] = entry
    print(f'{LANG} {name} D={D} V={len(vocab)} fam={entry["fam"]["real"]} use={entry["use"]["real"]} {time.time() - t0:.0f}s', flush=True)
json.dump(summary, open(f'{OUT}/summary_{"strat_" if STRAT else ""}{LANG}.json', 'w'), ensure_ascii=False, indent=0)
if STRAT: print('DONE', LANG, 'strat', flush=True); sys.exit()
with open(f'{OUT}/words_{LANG}.tsv', 'w', encoding='utf-8', newline='') as fh:
    wr = csv.writer(fh, delimiter='\t', lineterminator='\n')
    wr.writerow(['lang', 'list', 'method', 'word', 'units', 'f1', 'f2', 'LogRatio', 'p_one_sided', 'proper'])
    wr.writerows(wrows)
print('DONE', LANG, f'{time.time() - t0:.0f}s', flush=True)
