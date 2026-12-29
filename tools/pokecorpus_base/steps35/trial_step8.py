"""Trial, 12-29, of step 8 on the shared words of step 3 (L3): what Japanese shares over the whole franchise, is it shared in the translations too?
From a Japanese word that is shared (L3) and key (K1 or K2), over its mirrors of step 5.1 (mirrors_<lang>.tsv; content words):
  same       one of its translations is shared;
  together   none is alone, all of them counted as one word are;
  differs    together they are not shared either: with the games that use them clearly less, and what stands for the Japanese word there;
  rare       too rare together to judge;  none: no translation reaches 20 % of its uses.
And back: a translated word that is shared and key, over the Japanese words that make up 20 % or more of its uses. Output trial_step8.pkl. Not part of the method."""
import os, sys, csv, gzip, pickle, collections
import runs as R, shared as H
C = R.C; TL = ('en', 'fr', 'de'); OUT = C.p('steps35'); rd = lambda f: list(csv.DictReader(open(os.path.join(OUT, f), encoding='utf-8'), delimiter='\t'))
S = {L: H.Shared(L) for L in ('ja',) + TL}; X = {L: R.Lang(L) for L in ('ja',) + TL}
S3 = {L: {r['word']: r for r in rd(f'step3_{L}.tsv')} for L in S}
nom = lambda L, w: w in S3[L] and S3[L][w]['L3'] == 'locked' and 'key' in (S3[L][w]['K1'], S3[L][w]['K2'])
sh = lambda L, w: w in S3[L] and S3[L][w]['L3'] == 'locked'
F = {L: collections.defaultdict(list) for L in TL}; B = {L: collections.defaultdict(list) for L in TL}
for L in TL:
    for r in rd(f'mirrors_{L}.tsv'):
        w, t, f, b = r['ja_word'], r['translation'], float(r['forward']), float(r['back'])
        if X[L].content(t): F[L][w].append((t, f, b))
        if X['ja'].content(w) and b >= .2: B[L][t].append((w, f, b))
# renderings per member: every story and lore line of the members, a repeated Japanese line once
STORY = {r[0] for r in pickle.load(gzip.open(C.p('steps35', 'corpus_ja.pkl.gz')))['recs'] if r[2] in R.STORY}
AL = {L: pickle.load(gzip.open(C.p('align', f'ja-{L}.pkl.gz'))) for L in TL}
W = {w for w in S3['ja'] if nom('ja', w)}; REN = {L: collections.defaultdict(lambda: collections.defaultdict(collections.Counter)) for L in TL}; EX = {L: collections.defaultdict(list) for L in TL}; seen = set()
for g in [g for g in C.ORDER if g not in H.OUT_ and os.path.exists(C.p('tok', f'{g}.pkl.gz'))]:
    m = H.FAM.get(g, g); FM = {L: pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz'))) for L in ('ja',) + TL}
    for uid, v in FM['ja'].items():
        if uid not in STORY: continue
        js = []; last = ''
        for i, f in enumerate(v[0]):
            if f or not i: last = f
            js.append(f or last)
        hit = {i for i, w in enumerate(js) if w in W}
        if not hit or (m, tuple(js)) in seen: continue
        seen.add((m, tuple(js)))
        for L in TL:
            a = AL[L].get(uid)
            if a is None or uid not in FM[L]: continue
            s = FM[L][uid][0]; to = collections.defaultdict(set)
            for i, j in a.tolist():
                if i in hit and j < len(s) and s[j]: to[i].add(s[j])
            done = set()
            for i in hit:
                if js[i] in done: continue
                done.add(js[i]); ts = {t for q in hit if js[q] == js[i] for t in to[q]}
                for t in ts or {'–'}: REN[L][js[i]][m][t] += 1
                REN[L][js[i]][m]['#'] += 1
                if len(EX[L][js[i], m]) < 4000: EX[L][js[i], m].append((uid, tuple(ts)))
RES = {}
for L in TL:
    for w in W:
        ts = [t for t, f, b in F[L][w]]
        if not ts: RES[L, w] = ('none', [], None); continue
        one = [t for t in ts if sh(L, t)]
        if one: RES[L, w] = ('same', one, None); continue
        r = S[L].results([ts])[0]; RES[L, w] = ('together' if r[0] == 'locked' else 'differs' if r[0] == 'not' else 'rare', ts, r)
BACK = {}
for L in TL:
    for t in S3[L]:
        if not nom(L, t): continue
        ws = [w for w, f, b in B[L][t]]
        if not ws: BACK[L, t] = ('none', [], None); continue
        one = [w for w in ws if sh('ja', w)]
        if one: BACK[L, t] = ('same', one, None); continue
        r = S['ja'].results([ws])[0]; BACK[L, t] = ('together' if r[0] == 'locked' else 'differs' if r[0] == 'not' else 'rare', ws, r)
pickle.dump({'res': RES, 'back': BACK, 'ren': {L: {w: {m: dict(c) for m, c in v.items()} for w, v in REN[L].items()} for L in TL}, 'ex': {L: dict(EX[L]) for L in TL}, 'F': {L: dict(F[L]) for L in TL}, 'B': {L: dict(B[L]) for L in TL}}, open(os.path.join(OUT, 'trial_step8.pkl'), 'wb'))
if __name__ == '__main__':
    for L in TL: print(L, 'from Japanese', collections.Counter(v[0] for (l, w), v in RES.items() if l == L), '| back', collections.Counter(v[0] for (l, t), v in BACK.items() if l == L))
    print('all three same', sum(all(RES[L, w][0] == 'same' for L in TL) for w in W), 'of', len(W), '; same or together', sum(all(RES[L, w][0] in ('same', 'together') for L in TL) for w in W))
