"""Checks of the rare-word tracking (rescue.py, method steps 5.3 and 6, 12-26).
1. Completeness: every word of step 3's rare pile, and every word a keyword run could not judge in 4.1-4.3, has a row in
   rare_words_<lang>.tsv.gz, also when a group of it passed.
2. Counts and places: for 200 random rare words per language, the uses and messages counted again from the token tables
   of step 1 (build/tables/<Game>/tokens_<lang>.tsv.gz), over the newly written messages of load.py.
3. What step 6 would have lost under the rule before 12-26 (a rescued word leaves for its group).
4. Words between the two: all uses in one installment (a game with its remakes and sister versions), at least 2 users,
   not key in K3 and not rare anywhere, because so few uses cannot reach the key cut-off.
Prints a report; writes <BUILD>/steps35/check_rare.json."""
import os, sys, gzip, csv, json, collections, random, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
C = R.C; OUT = C.p('steps35'); random.seed(26); csv.field_size_limit(10**9)
FAM = {}
for fam in R.REFJSON['families']:
    for g in fam: FAM[g] = '/'.join(fam)
def tsvgz(p): return csv.DictReader(gzip.open(p, 'rt', encoding='utf-8'), delimiter='\t')
REP = {}
for L in ('ja', 'en', 'fr', 'de'):
    rep = {}; rw = {r['word']: r for r in tsvgz(os.path.join(OUT, f'rare_words_{L}.tsv.gz'))}
    res = pickle.load(gzip.open(os.path.join(OUT, f'rescue_{L}.pkl.gz')))
    X = R.Lang(L)
    # 1
    need = set(res['rescue']['3'])
    for g, s in res['rescue']['4.1'].items(): need |= s
    for kt, s in res['rescue']['4.3'].items(): need |= s
    for k, s in res['rescue']['4.2'].items(): need |= {w for w in s if X.KF[k][w] < 2 or len(X.KU[k][w]) < 2}
    rep['words a keyword run could not judge'] = len(need); rep['of these without a row'] = len(need - set(rw)); rep['rows for other words'] = len(set(rw) - need)
    pile = {w for w, p in res['pile'].items() if p == 'rare'}
    rep['rare pile'] = len(pile); rep['rare pile without the label'] = sum(1 for w in pile if rw.get(w, {}).get('rare_in_the_franchise') != '1')
    # 2
    recs = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))
    kept = {r[0] for r in recs['recs'] if r[7]}; games = recs['games']; del recs
    sample = set(random.sample(sorted(rw), 200)); cnt = collections.Counter(); msg = collections.defaultdict(set)
    for g in games:
        p = C.p('tables', g, f'tokens_{L}.tsv.gz')
        if not os.path.exists(p): continue
        with gzip.open(p, 'rt', encoding='utf-8') as fh:
            h = next(fh).rstrip('\n').split('\t'); iu, iform, ialso = h.index('uid'), h.index('form'), h.index('also')
            for line in fh:
                c = line.rstrip('\n').split('\t')
                if c[iu] not in kept: continue
                for w in [c[iform]] + (c[ialso].split(' ') if c[ialso] else []):
                    if w in sample: cnt[w] += 1; msg[w].add(c[iu])
    bad = []
    for w in sample:
        r = rw[w]; ids = {i for i in r['message_ids'].split(' (+')[0].split(' ') if i}
        if cnt[w] != int(r['uses']) or len(msg[w]) != int(r['messages']) or not ids <= msg[w]: bad.append((w, cnt[w], r['uses'], len(msg[w]), r['messages']))
    rep['rows recounted from the token tables'] = len(sample); rep['rows that differ'] = len(bad); rep['differences'] = bad[:5]
    # 3
    fs = list(tsvgz(os.path.join(OUT, f'fell_short_{L}.tsv.gz')))
    f3 = [r for r in fs if r['level'] == '3']; m = sum(r['mirror_groups_passed'] != '0' for r in f3); s = sum(r['mirror_groups_passed'] == '0' and r['subject_groups_passed'] != '' for r in f3)
    rep['rare in the franchise'] = len(f3); rep['old rule: gone to a mirror group'] = m; rep['old rule: gone to a subject group'] = s; rep['old rule: share lost to step 6'] = round(100 * (m + s) / len(f3), 1)
    f41 = [r for r in fs if r['level'] == '4.1']
    rep['word-game pairs rare in the game'] = len(f41); rep['old rule: pairs gone to a mirror or subject group'] = sum(r['mirror_groups_passed'] != '0' or r['subject_groups_passed'] != '' for r in f41)
    rep['rare in the franchise and found in general text'] = sum(1 for r in rw.values() if r['rare_in_the_franchise'] == '1' and r['everyday_level'] != 'absent')
    # 4
    k3 = {r['word'] for r in csv.DictReader(open(os.path.join(OUT, f'step41_{L}.tsv'), encoding='utf-8'), delimiter='\t')}
    gap = []
    for w, p in res['pile'].items():
        if w in rw or w in k3: continue
        gm = [g for g in X.G if X.G[g][w]]
        if len({FAM.get(g, g) for g in gm}) == 1: gap.append((X.F[w], w, gm[0], X.level(w)))
    gap.sort(key=lambda x: (-x[0], x[1]))
    rep['in one installment only, neither key nor rare'] = len(gap); rep['their uses'] = dict(collections.Counter(x[0] for x in gap))
    rep['examples found in general text'] = [f'{w} ({g}, {n})' for n, w, g, lv in gap if lv != 'absent'][:40]
    REP[L] = rep; print(L, json.dumps(rep, ensure_ascii=False), flush=True)
json.dump(REP, open(os.path.join(OUT, 'check_rare.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
