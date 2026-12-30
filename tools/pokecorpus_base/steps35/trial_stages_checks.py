"""Checks on trial_stages.py (12-30). All of them are Claude's additions.
  amounts:  how much text each group has, per line and per Pokémon.
  luck:     how many key words the same lists have when the number of stages is dealt out at random among lines with a similar amount of text (the ten bands of K5; 1,000 deals).
            A word is listed by K5 and the general-language test, as in step 4.3; the L2 filter is left out (it removes nothing here).
            Also for the ordinary Pokémon without the 27 lines of first partner Pokémon, which all have three stages (pool no first partners).
  others:   the same lists for other characteristics of the same Pokémon (type, Egg Group, colour, shape, generation), groups of 30 lines or more: does the test see
            differences where there are any?
  tendencies: smaller differences. A Japanese word counts when a group uses it more, or less, than chance gives once in 100, and one of its translations (step 5.1) does the
            same in at least two of English, French and German. The languages tell the same entries, so agreement shows that a difference is in what the entries say and not in one
            language's wording; it is no evidence against luck. So the same count is made on 1,000 random deals.
Three designs: line (all entries of a line), first (each line stands for its first Pokémon), last (for the Pokémon of its last stage).
Output <BUILD>/stages/checks.json, stages/tendencies.tsv. Usage: trial_stages_checks.py [amounts luck others tendencies]"""
import os, sys, csv, json, gzip, pickle, collections, statistics
import numpy as np
import runs as R, stages as ST
C = R.C; LS = ('ja', 'en', 'fr', 'de'); DES = ('line', 'first', 'last'); S = 1000; OUT = C.p('stages')
WHAT = sys.argv[1:] or ['amounts', 'luck', 'others', 'tendencies']
JF = os.path.join(OUT, 'checks.json'); J = json.load(open(JF, encoding='utf-8')) if os.path.exists(JF) else {}
def load(L):
    d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))
    return [(x[0], x[3], str(int(x[4].split('-')[1])), x[6], x[7]) for x in d['recs'] if x[2] == 'dex' and x[4] and x[4].startswith('dex-')]
REC = {L: load(L) for L in LS}; LG = {L: R.Lang(L) for L in LS}
def inside(i, u, pool, des): return i in ST.CHECKPOOL[pool] and not (des == 'first' and ST.depth(i) != 1 or des == 'last' and ST.depth(i) != ST.STAGES[u])
def docs(L, pool, des):
    D = {}; CT = collections.defaultdict(collections.Counter); n = collections.Counter()
    for uid, u, i, ws, kept in REC[L]:
        if inside(i, u, pool, des):
            k = (ST.STAGES[u], u); D.setdefault(k, set()).update(ws); n[k] += 1
            if kept: CT[k].update(ws)
    return D, CT, n
def tails(NB, KB, nw):
    d = R.dist([(int(NB[b]), int(KB[b]), int(nw[b])) for b in range(len(NB))], 0.0)
    return np.cumsum(d[::-1])[::-1], np.cumsum(d), float((np.arange(len(d)) * d).sum())
if 'amounts' in WHAT:
    J['amounts'] = []
    for pool in ST.POOL:
        for des in DES:
            D, _, n = docs('en', pool, des)
            for g in (1, 2, 3):
                k = [x for x in D if x[0] == g]; J['amounts'].append([pool, des, ST.LAB[g], len(k), statistics.median(n[x] for x in k), statistics.median(len(D[x]) for x in k)])
if 'luck' in WHAT:
    J['luck'] = []; J['luck_words'] = []
    for L in LS:
        for pool in ST.CHECKPOOL:
            for des in DES:
                D, CT, _ = docs(L, pool, des); allsum = np.zeros(S + 1)
                for g in (1, 2, 3):
                    K = R.K5({((1 if k == g else 0), u): ws for (k, u), ws in D.items()}); N = len(K.keys)
                    words = [w for w, us in K.users.items() if len(us) >= 3 and w and not R.isname(w) and LG[L].content(w)]; ix = {w: j for j, w in enumerate(words)}
                    a = np.array([(K.NB[b][0] - K.NB[b][1]) / K.NB[b][0] for b in K.band]); c = np.array([K.NB[b][1] / K.NB[b][0] for b in K.band])
                    U = np.zeros((len(words), N), np.float32); crit = np.full(len(words), 10 ** 6)
                    for j, w in enumerate(words):
                        U[j, K.users[w]] = 1; t, _, _ = tails([x[0] for x in K.NB], [x[1] for x in K.NB], np.bincount(K.band[K.users[w]], minlength=10))
                        ok = np.where(t < 1e-3)[0]
                        if len(ok): crit[j] = max(3, ok[0])
                    y = K.y.astype(np.float32); rng = np.random.default_rng(12); Y = np.empty((N, S + 1), np.float32); Y[:, 0] = y
                    for b in range(10):
                        i = np.where(K.band == b)[0]
                        for s in range(1, S + 1): Y[i, s] = rng.permutation(y[i])
                    f = U @ Y; key = (f >= crit[:, None]) & ((U @ (Y * a[:, None])) >= 2 * (U @ ((1 - Y) * c[:, None])))
                    T = np.zeros((len(words), N), np.float32); size = np.zeros(N, np.float32); ct_ = {((1 if k == g else 0), u): ct for (k, u), ct in CT.items()}
                    for q, kk in enumerate(K.keys):
                        ct = ct_.get(kk, {}); size[q] = sum(ct.values())
                        for w, v in ct.items():
                            if w in ix: T[ix[w], q] = v
                    tf = T @ Y; tn = size @ Y; gc = np.array([LG[L].gcrate(w) * R.NREF / 1e6 for w in words]); n = np.zeros(S + 1)
                    for s in range(S + 1):
                        j = np.where(key[:, s])[0]
                        if len(j): z = R.keyv(tf[j, s], tn[s], gc[j], R.NREF, np.full(len(j), 2)) == 'key'; n[s] = z.sum()
                        if len(j) and not s: J['luck_words'].append([L, pool, des, ST.LAB[g], [words[q] for q in j[z]]])
                    allsum += n; J['luck'].append([L, pool, des, ST.LAB[g], int(y.sum()), len(words), int(n[0]), round(float(n[1:].mean()), 3), float((n[1:] >= n[0]).mean())])
                J['luck'].append([L, pool, des, 'together', len(D), '', int(allsum[0]), round(float(allsum[1:].mean()), 3), float((allsum[1:] >= allsum[0]).mean())]); print(*J['luck'][-1], flush=True)
if 'others' in WHAT:
    rd = ST.rd; T = ST.TAGS(); COL = {r['pokemon_color_id']: r['name'] for r in rd('pokemon_color_names.csv') if r['local_language_id'] == '9'}; SHA = {r['pokemon_shape_id']: r['name'] for r in rd('pokemon_shape_prose.csv') if r['local_language_id'] == '9'}
    CH = {'number of stages': lambda u, i: {ST.LAB[ST.STAGES[ST.LINE[i]]]}, 'type': lambda u, i: {t for t in (T[u]['type_1'], T[u]['type_2']) if t}, 'Egg Group': lambda u, i: {t for t in (T[u]['egg_group_1'], T[u]['egg_group_2']) if t},
          'colour': lambda u, i: {COL[ST.SP[i]['color_id']]}, 'shape': lambda u, i: {SHA.get(ST.SP[i]['shape_id'], '?')}, 'generation': lambda u, i: {'Generation ' + ST.SP[i]['generation_id']}}
    J['others'] = []
    for L in LS:
        for des in DES:
            rows = [r for r in REC[L] if inside(r[2], r[1], 'ordinary', des)]
            for name, f in CH.items():
                res = {}
                for lab in sorted({x for r in rows for x in f(r[0], r[2])}):
                    D = {}; tf = collections.Counter()
                    for uid, u, i, ws, kept in rows:
                        y = lab in f(uid, i); D.setdefault((1 if y else 0, u), set()).update(ws)
                        if y and kept: tf.update(ws)
                    n = sum(k[0] for k in D)
                    if n < 30: continue
                    K = R.K5(D); tn = sum(tf.values())
                    res[lab] = (n, sum(1 for w in K.users if w and not R.isname(w) and LG[L].content(w) and K.word(w)[0] == 'key' and R.key1(tf[w], tn, LG[L].gcrate(w) * R.NREF / 1e6, R.NREF, 2) == 'key'))
                v = [x[1] for x in res.values()]; J['others'].append([L, des, name, len(v), round(sum(v) / len(v), 2), min(v), max(v), res]); print(*J['others'][-1][:7], flush=True)
if 'tendencies' in WHAT:
    CAND = pickle.load(gzip.open(C.p('steps35', 'mirrors.pkl.gz')))['CAND']; J['tendencies'] = []; rows = []
    for pool in ('ordinary', 'all'):
        for des in DES:
            DD = {L: docs(L, pool, des)[0] for L in LS}; keys = sorted(set.intersection(*(set(DD[L]) for L in LS))); N = len(keys); lab = np.array([k[0] for k in keys])
            def bands(v):
                b = np.empty(N, int)
                for q, i in enumerate(np.array_split(np.argsort(np.array(v), kind='stable'), 10)): b[i] = q
                return b
            bs = bands([sum(len(DD[L][k]) for L in LS) for k in keys]); rng = np.random.default_rng(12); P0 = np.empty((N, S + 1), int); P0[:, 0] = np.arange(N)
            for b in range(10):
                i = np.where(bs == b)[0]
                for s in range(1, S + 1): P0[i, s] = rng.permutation(i)
            LABS = lab[P0]; sig = {}
            for L in LS:
                band = bands([len(DD[L][k]) for k in keys]); us = collections.defaultdict(list)
                for i, k in enumerate(keys):
                    for w in DD[L][k]: us[w].append(i)
                words = [w for w, x in us.items() if len(x) >= 6 and w and not R.isname(w) and LG[L].content(w)]; U = np.zeros((len(words), N), np.float32)
                for j, w in enumerate(words): U[j, us[w]] = 1
                NB = np.bincount(band, minlength=10); nw = np.stack([U[:, band == b].sum(1) for b in range(10)], 1).astype(int)
                for g in (1, 2, 3):
                    Y = (LABS == g).astype(np.float32); f = (U @ Y).astype(int); KB = [int(Y[band == b, 0].sum()) for b in range(10)]
                    hi = np.zeros(f.shape, bool); lo = np.zeros(f.shape, bool); ph = np.ones(len(words)); pl = np.ones(len(words)); ex = np.zeros(len(words))
                    for j in range(len(words)):
                        t, c, ex[j] = tails(NB, KB, nw[j]); t = np.append(t, 0); c = np.append(c, 1.0); m = np.minimum(f[j], len(t) - 1)
                        hi[j] = t[m] < .01; lo[j] = c[np.minimum(f[j], len(c) - 2)] < .01; ph[j] = t[m[0]]; pl[j] = c[min(f[j][0], len(c) - 2)]
                    sig[(L, g, 'more')] = (words, hi, ph, f[:, 0], ex, U.sum(1)); sig[(L, g, 'less')] = (words, lo, pl, f[:, 0], ex, U.sum(1))
            tot = np.zeros(S + 1); tot4 = np.zeros(S + 1)
            for g in (1, 2, 3):
                for e in ('more', 'less'):
                    jw, js, jp, jf, jx, ja = sig[('ja', g, e)]; cnt = np.zeros((len(jw), S + 1), int); note = [{} for _ in jw]
                    for L in LS[1:]:
                        w2, s2, p2, f2, x2, a2 = sig[(L, g, e)]; ix = {w: i for i, w in enumerate(w2)}
                        for j, w in enumerate(jw):
                            tr = [t for t in CAND[L].get(w, {}) if t in ix]
                            if not tr: continue
                            cnt[j] += s2[[ix[t] for t in tr]].any(0); q = [t for t in tr if s2[ix[t], 0]]
                            if q: note[j][L] = [(t, int(f2[ix[t]]), int(a2[ix[t]] - f2[ix[t]]), float(p2[ix[t]])) for t in q]
                    ok = js & (cnt >= 2); tot += ok.sum(0); tot4 += (js & (cnt == 3)).sum(0)
                    for j in np.where(ok[:, 0])[0]:
                        rows.append([pool, des, ST.LAB[g], e, jw[j], int(jf[j]), int((lab == g).sum()), int(ja[j] - jf[j]), int((lab != g).sum()), round(float(jx[j]), 1), f'{jp[j]:.1e}', 1 + len(note[j])] + ['; '.join(f'{t} {a}/{b} ({p:.0e})' for t, a, b, p in note[j].get(L, [])) for L in LS[1:]])
            J['tendencies'].append([pool, des, N, int(tot[0]), round(float(tot[1:].mean()), 2), float((tot[1:] >= tot[0]).mean()), int(tot4[0]), round(float(tot4[1:].mean()), 2), float((tot4[1:] >= tot4[0]).mean())]); print(*J['tendencies'][-1], flush=True)
    with open(os.path.join(OUT, 'tendencies.tsv'), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['pool', 'design', 'group', 'uses_it', 'word_ja', 'lines_of_group', 'of', 'other_lines', 'of', 'expected_in_group', 'chance', 'languages', 'en', 'fr', 'de']); w.writerows(sorted(rows, key=lambda r: (r[0] != 'ordinary', DES.index(r[1]), float(r[10]))))
json.dump(J, open(JF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved')
