"""Steps 3 and 4 of drafts/proposed-method.md on all of PokéCorpus, in Japanese, English, French and German.

Step 3: K1 (general corpus), K2 (other franchises), L3 (the franchise's games), L4 (the franchises) on every word that
is not set aside and not a name; four piles; nominated = franchise lockword also key in K1 or K2; the label "shared by
all games" (L4 locked and K1 key), weak (method: the other franchises are few and mixed in genre).
Step 4.1: K3 per game (pokemon_reference.json) on franchise keywords that are not locked and on ordinary words.
Step 4.2: K4 per kind of text against the other kinds of text in the games that have it; L2 across the types (Pokédex,
moves); style words = K4 key and L2 locked.
Step 4.3: per type (Pokédex, moves): K5, the general-language test (K1 on the type's text), not a style word of the
kind; L1 label over the games that newly wrote the type's texts; everyday level.
Step 4.4: per member (evolution line, move) of every type: K6 at both ends (high end: key against the type's other
members, users = the member's entries; also against the general corpus: jargon, else voice; low end: the type's words of
step 4.3 that the rest would give 3 or more uses in a text of the member's length and the member uses at most half as
often).
Words that are "cannot tell" in a keyword run of 4.1-4.3 or in L2 (not set aside, not names) are listed for step 5.
Output <BUILD>/steps35/: step3_<lang>.tsv, step41_<lang>.tsv, step42_<lang>.tsv, step43_<lang>.tsv, step44_<lang>.tsv,
rescue_<lang>.pkl.gz, steps34.json."""
import os, sys, gzip, pickle, collections, csv, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
import shared
from runs import keyv, key1, lock_words, low_end, g2v, lrv, isname
LANGS = sys.argv[1:] or ['ja', 'en', 'fr', 'de']
OUT = R.C.p('steps35')
def tsv(name, header, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(header); w.writerows(rows)
summary = json.load(open(os.path.join(OUT, 'steps34.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'steps34.json')) else {}
for L in LANGS:
    X = R.Lang(L); S = {'load': X.load_stat, 'messages counted (newly written)': dict(X.n_msgs), 'tokens (story and lore)': X.N,
                       'other franchises': {fr: sum(c.values()) for fr, c in X.OTH.items()}, 'K3 games': len(X.L3M), 'L3 members': len(set(shared.FAM.get(g, g) for g in X.L3M if g not in shared.OUT_))}
    print(L, 'loaded', S['tokens (story and lore)'], flush=True)
    rescue = {'3': set(), '4.1': {}, '4.2': {}, '4.3': {}}
    # ---------------- step 3 ----------------
    words = sorted(w for w in X.F if X.content(w))
    f1 = np.array([X.F[w] for w in words], float); us = np.array([len(X.U[w]) for w in words])
    gcf = np.array([X.gcrate(w) * R.NREF / 1e6 for w in words]); of = np.array([X.O[w] for w in words], float)
    k1 = keyv(f1, X.N, gcf, R.NREF, us); k2 = keyv(f1, X.N, of, X.NO, us)
    g1 = g2v(f1, X.N, gcf, R.NREF); r1 = lrv(f1, X.N, gcf, R.NREF); g2_ = g2v(f1, X.N, of, X.NO); r2 = lrv(f1, X.N, of, X.NO)
    SH = shared.Shared(L).words(words); l3 = {w: v[0] for w, v in SH.items()}; l4 = lock_words(words, X.L4M)
    PILE = {}; rows = []
    for i, w in enumerate(words):
        a, b, c = k1[i], k2[i], l3[w]
        if c == 'locked': p = 'franchise lockword'
        elif a == 'key' or b == 'key': p = 'franchise keyword'
        elif a == 'cannot' and b == 'cannot' and c == 'cannot': p = 'rare'
        else: p = 'ordinary'
        PILE[w] = p
        nom = p == 'franchise lockword' and (a == 'key' or b == 'key')
        shared_ = l4[w] == 'locked' and a == 'key'
        if p == 'rare': rescue['3'].add(w)
        rows.append([w, int(f1[i]), int(us[i]), round(X.gcrate(w), 3), X.level(w), a, round(float(g1[i]), 2), round(float(r1[i]), 3),
                     int(of[i]), b, round(float(g2_[i]), 2), round(float(r2[i]), 3), c, l4[w], p, int(nom), int(shared_), ' '.join(SH[w][1]), ' '.join(SH[w][2]), int(SH[w][3])])
    rows.sort(key=lambda r: -r[1])
    tsv(f'step3_{L}.tsv', ['word', 'count', 'users', 'general_rate_per_million', 'everyday_level', 'K1', 'K1_G2', 'K1_LR',
                           'other_franchises_count', 'K2', 'K2_G2', 'K2_LR', 'L3', 'L4', 'pile', 'nominated', 'shared_by_all_games', 'L3_used_less_in', 'L3_used_more_in', 'L3_steady'], rows)
    piles = collections.Counter(PILE.values())
    S['step3'] = {'words': len(words), 'piles': dict(piles), 'K1': dict(collections.Counter(k1.tolist())), 'K2': dict(collections.Counter(k2.tolist())),
                  'L3': dict(collections.Counter(l3.values())), 'L4': dict(collections.Counter(l4.values())),
                  'L3 steady': [r[0] for r in rows if r[19]],
                  'nominated': [r[0] for r in rows if r[15]][:60], 'n nominated': sum(r[15] for r in rows),
                  'shared by all games': [r[0] for r in rows if r[16]][:60], 'n shared by all games': sum(r[16] for r in rows),
                  'franchise keywords, most used': [r[0] for r in rows if r[14] == 'franchise keyword'][:40],
                  'key in K2, not in K1 (most used)': [r[0] for r in rows if r[9] == 'key' and r[5] != 'key'][:30],
                  'key in K1, not in K2 (most used)': [r[0] for r in rows if r[5] == 'key' and r[9] != 'key'][:30]}
    print(L, 'step 3', dict(piles), flush=True)
    # ---------------- step 4.1 ----------------
    rows = []; S41 = {}
    for g in X.L3M:
        ref = X.k3_ref(g); n1 = sum(X.G[g].values()); n2 = sum(ref.values())
        ws = [w for w in X.G[g] if PILE.get(w) in ('franchise lockword', 'franchise keyword', 'ordinary')]
        if not ws: continue
        a = np.array([X.G[g][w] for w in ws], float); b = np.array([ref[w] for w in ws], float)
        u = np.array([len(X.GU[g][w]) for w in ws])
        res = keyv(a, n1, b, n2, u); gg = g2v(a, n1, b, n2); ll = lrv(a, n1, b, n2)
        keys = [i for i in range(len(ws)) if res[i] == 'key']
        rescue['4.1'][g] = {ws[i] for i in range(len(ws)) if res[i] == 'cannot'}
        for i in sorted(keys, key=lambda i: -gg[i]):
            rows.append([g, ws[i], int(a[i]), int(b[i]), int(u[i]), round(float(gg[i]), 2), round(float(ll[i]), 3)])
        S41[g] = {'tokens': n1, 'words tested': len(ws), 'key': len(keys), 'cannot tell': len(rescue['4.1'][g]),
                  'top': [ws[i] for i in sorted(keys, key=lambda i: -gg[i])[:12]]}
    # (user, 12-27: "Yes to all.") a word whose uses are all in one installment (a game with its remakes and sister versions) and that is
    # key in none of its games is too rare for K3 to judge, however K3 marked it: "cannot tell" in each of its games
    k3key = {r[1] for r in rows}; fam = lambda g: frozenset({g} | set(R.FAMILY.get(g, ()))); one = collections.Counter()
    for w, p in PILE.items():
        if p not in ('franchise lockword', 'franchise keyword', 'ordinary') or w in k3key: continue
        gs = [g for g in X.G if X.G[g][w]]
        if gs and all(h in fam(gs[0]) for h in gs):
            for g in gs:
                if g in rescue['4.1'] and w not in rescue['4.1'][g]: rescue['4.1'][g].add(w); S41[g]['cannot tell'] += 1; one[w] += 1
    S['one installment only, too few to be key'] = len(one)
    tsv(f'step41_{L}.tsv', ['game', 'word', 'count_in_game', 'count_in_reference', 'users_in_game', 'G2', 'LR'], rows)
    S['step4.1'] = S41
    print(L, 'step 4.1', sum(v['key'] for v in S41.values()), flush=True)
    # ---------------- step 4.2 ----------------
    rows = []; S42 = {}; STYLE = {}
    for kind in R.KINDS:
        tgt = X.KF[kind]; n1 = sum(tgt.values())
        if not n1: continue
        gms = [g for g, c in X.KG[kind].items() if sum(c.values())]
        ref = collections.Counter()
        for k in R.KINDS:
            if k != kind:
                for g in gms: ref.update(X.KG[k].get(g, {}))
        n2 = sum(ref.values())
        ws = sorted(w for w in tgt if w and not isname(w))
        a = np.array([tgt[w] for w in ws], float); b = np.array([ref[w] for w in ws], float)
        u = np.array([len(X.KU[kind][w]) for w in ws])
        k4 = keyv(a, n1, b, n2, u); gg = g2v(a, n1, b, n2); ll = lrv(a, n1, b, n2)
        has_types = kind in ('dex', 'move')
        l2 = lock_words(ws, {T: X.TY[(kind, T)] for T in R.TYPES if X.TY[(kind, T)]}) if has_types else {}
        style = [w for i, w in enumerate(ws) if k4[i] == 'key' and l2.get(w) == 'locked']
        STYLE[kind] = set(style)
        rescue['4.2'][kind] = {w for i, w in enumerate(ws) if X.content(w) and (k4[i] == 'cannot' or l2.get(w) == 'cannot')}
        for i, w in enumerate(ws):
            if k4[i] == 'key' or l2.get(w) == 'locked':
                rows.append([kind, w, int(a[i]), int(b[i]), int(u[i]), k4[i], round(float(gg[i]), 2), round(float(ll[i]), 3),
                             l2.get(w, 'no types'), int(w in STYLE[kind]), int(X.setaside(w))])
        S42[kind] = {'tokens': n1, 'reference tokens': n2, 'games': len(gms), 'K4': dict(collections.Counter(k4.tolist())),
                     'L2': dict(collections.Counter(l2.values())) if has_types else 'no types for this kind of text',
                     'style words': len(style), 'style examples': sorted(style, key=lambda w: -tgt[w])[:40],
                     'K4 key, most used': [ws[i] for i in sorted(range(len(ws)), key=lambda i: -a[i]) if k4[i] == 'key'][:30],
                     'cannot tell (to step 5)': len(rescue['4.2'][kind])}
    tsv(f'step42_{L}.tsv', ['kind', 'word', 'count', 'count_other_kinds', 'users', 'K4', 'G2', 'LR', 'L2', 'style_word', 'set_aside'], rows)
    S['step4.2'] = S42
    print(L, 'step 4.2', {k: v['style words'] for k, v in S42.items()}, flush=True)
    # ---------------- step 4.3 ----------------
    rows = []; S43 = {}; TW = {}
    for kind in ('dex', 'move'):
        for T in R.TYPES:
            k5 = X.k5(kind, T); tf = X.TY[(kind, T)]; tn = sum(tf.values())
            res = {w: k5.word(w) for w in k5.users if w and not isname(w)}
            key5 = [w for w, r in res.items() if r[0] == 'key']
            second = [w for w, r in res.items() if r[0] == 'second']
            gc = dict(zip(key5, keyv([tf[w] for w in key5], max(tn, 1), [X.gcrate(w) * R.NREF / 1e6 for w in key5], R.NREF, [2] * len(key5)))) if key5 else {}
            tw = sorted((w for w in key5 if gc.get(w) == 'key' and w not in STYLE.get(kind, ()) and not X.setaside(w)), key=lambda w: res[w][3])
            l1 = lock_words(tw, {g: c for g, c in X.TYG[(kind, T)].items() if sum(c.values())}, three=False)
            TW[(kind, T)] = tw
            rescue['4.3'][(kind, T)] = {w for w, r in res.items() if r[0] == 'cannot' and X.content(w)}
            for w in tw:
                r = res[w]
                rows.append([kind, T, w, r[1], round(float(np.log2(r[2])), 3) if r[2] not in (None, float('inf')) else 'inf', f'{r[3]:.2e}',
                             tf[w], l1[w], X.level(w)])
            S43[f'{kind} {T}'] = {'units of the type': int(k5.y.sum()), 'other units': int((k5.y == 0).sum()), 'K5 key': len(key5), 'second list (1/1000-1/100)': len(second),
                                 'dropped by the general-language test': sorted((w for w in key5 if gc.get(w) != 'key'), key=lambda w: -tf[w])[:20],
                                 'dropped as style words (4.2)': sorted(w for w in key5 if gc.get(w) == 'key' and w in STYLE.get(kind, ())),
                                 'dropped as set aside': sorted(w for w in key5 if gc.get(w) == 'key' and X.setaside(w) and w not in STYLE.get(kind, ())),
                                 "type's words": len(tw), 'L1': dict(collections.Counter(l1.values())),
                                 'everyday': dict(collections.Counter(X.level(w) for w in tw)), 'words': tw[:40],
                                 'K5 cannot tell (to step 5)': len(rescue['4.3'][(kind, T)])}
    tsv(f'step43_{L}.tsv', ['kind', 'type', 'word', 'units_of_type', 'log2_MH_ratio', 'chance', 'count_in_type_text', 'L1', 'everyday_level'], rows)
    S['step4.3'] = S43
    print(L, 'step 4.3', sum(v["type's words"] for v in S43.values()), flush=True)
    # ---------------- step 4.4 ----------------
    rows = []; S44 = {}
    for kind in ('dex', 'move'):
        for T in R.TYPES:
            mem = X.MEM[(kind, T)]; tot = collections.Counter()
            for c in mem.values(): tot.update(c)
            NT = sum(tot.values()); withkey = 0; npairs = collections.Counter(); avoid = 0; ex = []; avex = []
            twset = TW[(kind, T)]
            for m, c in mem.items():
                n1 = sum(c.values()); ws = [w for w in c if w and not isname(w)]
                if not ws or NT - n1 <= 0: continue
                a = np.array([c[w] for w in ws], float); b = np.array([tot[w] - c[w] for w in ws], float)
                u = np.array([len(X.MEME[(kind, T)][m][w]) for w in ws])
                res = keyv(a, n1, b, NT - n1, u)
                keys = [ws[i] for i in range(len(ws)) if res[i] == 'key']
                npairs.update(res.tolist())
                if keys:
                    withkey += 1
                    gk = dict(zip(keys, keyv([c[w] for w in keys], n1, [X.gcrate(w) * R.NREF / 1e6 for w in keys], R.NREF, [2] * len(keys))))
                    for w in keys:
                        rows.append([kind, T, m, w, c[w], tot[w] - c[w], 'high', 'jargon' if gk[w] == 'key' else 'voice'])
                    if len(ex) < 6: ex.append((m, sorted(keys, key=lambda w: -c[w])[:5]))
                for w in twset:
                    if low_end(c[w], n1, tot[w] - c[w], NT - n1) == 'less':
                        avoid += 1; rows.append([kind, T, m, w, c[w], tot[w] - c[w], 'low (avoids a type word)', ''])
                        if len(avex) < 6: avex.append((m, w))
            S44[f'{kind} {T}'] = {'members': len(mem), 'members with a key word': withkey, 'word-member results': dict(npairs),
                                 'examples': ex, 'avoided type words (pairs)': avoid, 'avoided examples': avex}
    tsv(f'step44_{L}.tsv', ['kind', 'type', 'member', 'word', 'count_in_member', 'count_in_rest', 'end', 'jargon_or_voice'], rows)
    S['step4.4'] = S44
    with gzip.open(os.path.join(OUT, f'rescue_{L}.pkl.gz'), 'wb') as fh: pickle.dump({'rescue': rescue, 'pile': PILE, 'style': STYLE, 'type_words': TW}, fh, protocol=5)
    summary[L] = S
    json.dump(summary, open(os.path.join(OUT, 'steps34.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(L, 'done', flush=True)
