"""Word alignment of one language pair over all of PokéCorpus (step 1.1 of drafts/proposed-method.md): eflomal
(Östling and Tiedemann) in both directions, combined with grow-diag-final-and, as align_run.py of the type keyness
work. Japanese and Korean are aligned by the tokenizer's forms, English, French and German by their dictionary forms
(lemmatize.py; a token that is not counted keeps its lower-cased form here, so that every position is aligned).
A pair of lines that occurs more than once (reprints) is aligned once, and its links are given to every message.
Only messages whose two sides are written in their languages are aligned (langid.py: Japanese as the original,
English, French and German as their own language).
Output build/align/<src>-<tgt>.pkl.gz: {uid: links}, links a numpy int16 array of (source index, target index) rows.

A correction of the base (new, 12-26): python3 align.py <src> <tgt> <earlier build>. eflomal draws at random, so a second
full run would move links, and with them kana corrections, in lines that did not change. Instead every pair of lines
with the same tokens on both sides as in the earlier build keeps its links (also when a token's dictionary form was corrected: a link
joins positions), and only the other pairs are aligned, with
the kept links as eflomal's priors (how often each word was linked to each other word, jumps, and links per word)."""
import sys, os, gzip, pickle, time, collections
import numpy as np
import eflomal
import config as C
S, T = sys.argv[1], sys.argv[2]
OLD = sys.argv[3] if len(sys.argv) > 3 else None
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
def seqs(lang, g, tok):
    if lang in ('ja', 'ko'):
        return {u: [x[1] for x in r[lang]] for u, r in tok.items() if r.get(lang)}
    fm = pickle.load(gzip.open(C.p('forms', lang, f'{g}.pkl.gz')))
    return {u: [f or x[1] for f, x in zip(fm[u][0], tok[u][lang])] for u in fm}
enc = lambda seq: ' '.join(w.replace(' ', '_') for w in seq) if seq else '∅'
key_of, uniq = {}, {}
skipped = 0
for g in games:
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    JS = {u: v[1] for u, v in pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz'))).items()}
    def ok(u, lang):
        return C.ja_usable(LG.get(u), JS.get(u, '')) if lang == 'ja' else C.tr_usable(LG.get(u), lang)
    a, b = seqs(S, g, tok), seqs(T, g, tok)
    for u in a.keys() & b.keys():
        if not (ok(u, S) and ok(u, T)): skipped += 1; continue
        k = (enc(a[u]), enc(b[u]))
        key_of[u] = uniq.setdefault(k, len(uniq))
src = [None] * len(uniq); trg = [None] * len(uniq); n_src = [0] * len(uniq); n_trg = [0] * len(uniq)
for (x, y), i in uniq.items():
    src[i], trg[i] = x, y
    n_src[i] = 0 if x == '∅' else x.count(' ') + 1; n_trg[i] = 0 if y == '∅' else y.count(' ') + 1
links = [None] * len(src)
if OLD:
    al = pickle.load(gzip.open(os.path.join(OLD, 'align', f'{S}-{T}.pkl.gz')))
    raw = lambda r, lang: [x[1] for x in r.get(lang) or ()]
    for g in games:
        if not os.path.exists(os.path.join(OLD, 'tok', f'{g}.pkl.gz')): continue
        tok = pickle.load(gzip.open(os.path.join(OLD, 'tok', f'{g}.pkl.gz'))); new = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
        for u, r in new.items():
            if u not in key_of or u not in al or links[key_of[u]] is not None or u not in tok: continue
            if raw(r, S) == raw(tok[u], S) and raw(r, T) == raw(tok[u], T): links[key_of[u]] = al[u]
    del al, tok, new
del uniq
todo = [i for i in range(len(src)) if links[i] is None]
print(S, T, 'messages', len(key_of), 'distinct pairs', len(src), 'left out (a side not in its language, langid.py)', skipped, flush=True)
fwd_f, rev_f = C.p('align', f'tmp_{S}-{T}.fwd'), C.p('align', f'tmp_{S}-{T}.rev')
t0 = time.time()
kw = {}
if OLD:
    keep = [i for i in range(len(src)) if links[i] is not None]
    print(S, T, 'kept', len(keep), 'to align', len(todo), flush=True)
    kl = [' '.join(f'{x}-{y}' for x, y in links[i].tolist()) for i in keep]
    pr = eflomal.calculate_priors([src[i] for i in keep], [trg[i] for i in keep], kl, kl)
    pf = C.p('align', f'tmp_{S}-{T}.priors')
    with open(pf, 'w', encoding='utf-8') as fh: eflomal.write_priors(fh, *pr)
    del pr, kl
    kw['priors_input'] = open(pf, encoding='utf-8')
eflomal.Aligner().align([src[i] for i in todo], [trg[i] for i in todo], links_filename_fwd=fwd_f, links_filename_rev=rev_f, quiet=True, **kw)
if OLD: kw['priors_input'].close(); os.remove(pf)
print(S, T, 'aligned in', round(time.time() - t0), 's', flush=True)
NB = [(-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
def gdfa(f, r):
    A = set(f & r); U = f | r
    Ss = {i for i, j in A}; Ts = {j for i, j in A}
    grew = True
    while grew:
        grew = False
        for (i, j) in sorted(A):
            for di, dj in NB:
                p = (i + di, j + dj)
                if p in U and p not in A and (p[0] not in Ss or p[1] not in Ts):
                    A.add(p); Ss.add(p[0]); Ts.add(p[1]); grew = True
    for p in sorted(U):
        if p not in A and p[0] not in Ss and p[1] not in Ts:
            A.add(p); Ss.add(p[0]); Ts.add(p[1])
    return sorted(A)
def read(fn):
    for l in open(fn):
        yield {tuple(map(int, p.split('-'))) for p in l.split()}
for i, (f, r) in zip(todo, zip(read(fwd_f), read(rev_f))):
    n, m = n_src[i], n_trg[i]
    a = [(x, y) for x, y in gdfa(f, r) if x < n and y < m]
    links[i] = np.array(a, dtype=np.int16).reshape(-1, 2)
out = {u: links[i] for u, i in key_of.items()}
with gzip.open(C.p('align', f'{S}-{T}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
os.remove(fwd_f); os.remove(rev_f)
print(S, T, 'links', sum(len(v) for v in links), 'messages', len(out), flush=True)
