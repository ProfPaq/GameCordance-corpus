"""Step 5.1 and 5.2 of drafts/proposed-method.md on all of PokéCorpus: mirrors and the places without one.

Lines: the newly written Japanese originals (load.py, kept in Japanese) of the kinds counted (story and lore, and move
descriptions), with the English, French and German versions that are the language's own; word links of step 1
(build/align: ja-en, ja-fr, ja-de, en-fr, en-de, fr-de). A Japanese position counts under its word (a position that a
join or compound put into the word before it counts under that word); a translated position under its dictionary form.
Units: as load.py (evolution line, move, item, reprint group, text unit). For an original word w and a translated word t:
  forward = units where w and t are linked / units where w occurs; back = units where they are linked / units where t
  occurs (in the lines of this language pair). Candidate: forward >= 20 % and (linked in 3 units or more, or confirmed
  across languages: on a line, w is linked to t and to a word t2 of another translation, and t and t2 are linked).
  Full member (mirror): back >= 50 %; partial member otherwise.
Labels (content words: not names, not set aside): mirrored (linked to a full member), lumped (to a partial member only),
other rendering (to words that are no candidate), dropped (linked to nothing); a translated content word linked to
nothing: added. Per original word and language: no mirror (3 units or more, no full member), split (2 full members or
more), cannot tell (under 3 units and no pairing confirmed across languages).
Output <BUILD>/steps35/mirrors.pkl.gz (candidates, unit counts, aligned occurrences of partial members),
mirrors_<lang>.tsv, words_<lang>.tsv, places_<lang>.tsv.gz."""
import os, sys, gzip, pickle, collections, csv, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runs as R
C = R.C
TL = ('en', 'fr', 'de')
OUT = C.p('steps35')
d = pickle.load(gzip.open(C.p('steps35', 'corpus_ja.pkl.gz'))); games = d['games']
INFO = {uid: (gi, k, u, ty) for uid, gi, k, u, s, ty, ws, kept in d['recs'] if kept}
del d
GC = {L: R.load_gc(L) for L in ('ja',) + TL}
def content(L, w): return bool(w) and not R.isname(w) and not GC[L].get(w, (0, '', False))[2]
# ---- the lines ----
AL = {}
for p in ('ja-en', 'ja-fr', 'ja-de', 'en-fr', 'en-de', 'fr-de'):
    a = pickle.load(gzip.open(C.p('align', f'{p}.pkl.gz')))
    AL[p] = {u: v for u, v in a.items() if u in INFO}
    del a
    print('links', p, len(AL[p]), flush=True)
LINES = []   # (uid, js, {L: ls})
for g in games:
    FM = {L: pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz'))) for L in ('ja',) + TL}
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    for uid, (forms, fixes, also) in FM['ja'].items():
        if uid not in INFO: continue
        js, hid, last, h = [], [], '', 0
        for i, f in enumerate(forms):
            if f or not i: last = f; h = i
            js.append(f or last); hid.append(h)
        ls = {}
        for L in TL:
            if uid in FM[L] and C.tr_usable(LG.get(uid), L) and uid in AL[f'ja-{L}']:
                ls[L] = [f or None for f in FM[L][uid][0]]
        if ls: LINES.append((uid, js, hid, ls))
    del FM
print('lines', len(LINES), flush=True)
def links(uid, a, b):
    """Links of the pair a-b as (index in a, index in b)."""
    if f'{a}-{b}' in AL:
        v = AL[f'{a}-{b}'].get(uid); return [] if v is None else [(int(x), int(y)) for x, y in v.tolist()]
    v = AL[f'{b}-{a}'].get(uid); return [] if v is None else [(int(y), int(x)) for x, y in v.tolist()]
# ---- pass 1: units ----
wu = {L: collections.defaultdict(set) for L in TL}; tu = {L: collections.defaultdict(set) for L in TL}
pair_u = {L: collections.defaultdict(set) for L in TL}; conf = {L: set() for L in TL}
for uid, js, hid, ls in LINES:
    u = INFO[uid][2]
    lk = {L: links(uid, 'ja', L) for L in ls}
    for L, s in ls.items():
        for w in set(js): wu[L][w].add(u)
        for t in set(s):
            if t: tu[L][t].add(u)
        for i, j in lk[L]:
            if i < len(js) and j < len(s) and js[i] and s[j]: pair_u[L][(js[i], s[j])].add(u)
    for L in ls:   # confirmed across languages
        for L2 in ls:
            if L2 == L: continue
            ja2 = collections.defaultdict(set)
            for i, j2 in lk[L2]: ja2[i].add(j2)
            ll = set(links(uid, L, L2))
            for i, j in lk[L]:
                if i < len(js) and j < len(ls[L]) and js[i] and ls[L][j] and any((j, j2) in ll for j2 in ja2.get(i, ())):
                    conf[L].add((js[i], ls[L][j]))
CAND = {L: collections.defaultdict(dict) for L in TL}; PAIR = {L: {} for L in TL}
for L in TL:
    for (w, t), us in pair_u[L].items():
        fwd = len(us) / len(wu[L][w]); back = len(us) / len(tu[L][t])
        route = 'seen often' if len(us) >= 3 else ('confirmed' if (w, t) in conf[L] else None)
        if fwd >= 0.2 and route:
            CAND[L][w][t] = 'full' if back >= 0.5 else 'partial'
            PAIR[L][(w, t)] = (len(us), round(fwd, 4), round(back, 4), route)
    print(L, 'candidates', len(PAIR[L]), 'full', sum(1 for v in CAND[L].values() for k in v.values() if k == 'full'), flush=True)
# ---- pass 2: labels, aligned occurrences of partial members ----
lab = {L: collections.defaultdict(collections.Counter) for L in TL}; added = {L: collections.Counter() for L in TL}
occ = {L: collections.defaultdict(collections.Counter) for L in TL}     # (w, t) partial -> (gi, kind, types) -> uses
occu = {L: collections.defaultdict(set) for L in TL}                    # (w, t) partial -> {(gi, kind, unit)}
places = {L: gzip.open(os.path.join(OUT, f'places_{L}.tsv.gz'), 'wt', encoding='utf-8') for L in TL}
for L in TL: places[L].write('message\tposition\tlanguage\tword\tlabel\tlinked_to\n')
for uid, js, hid, ls in LINES:
    gi, k, u, ty = INFO[uid]
    heads = sorted(set(hid))
    for L, s in ls.items():
        lk = links(uid, 'ja', L); to = collections.defaultdict(set); tl = set()
        for i, j in lk:
            if i < len(js) and j < len(s): to[hid[i]].add(j); tl.add(j)   # a word's positions together
        for i in heads:
            w = js[i]
            if not w: continue
            ts = {s[j] for j in to.get(i, ()) if s[j]}
            for t in ts:
                if CAND[L].get(w, {}).get(t) == 'partial':
                    occ[L][(w, t)][(gi, k, ty)] += 1; occu[L][(w, t)].add((gi, k, u))
            if not content('ja', w): continue
            if not ts: lb = 'dropped'
            else:
                kinds = [CAND[L].get(w, {}).get(t) for t in ts]
                lb = 'mirrored' if 'full' in kinds else 'lumped' if 'partial' in kinds else 'other rendering'
            lab[L][w][lb] += 1
            places[L].write(f'{uid}\t{i}\tja\t{w}\t{lb}\t{"|".join(sorted(ts))}\n')
        for j, t in enumerate(s):
            if j not in tl and t and content(L, t):
                added[L][t] += 1; places[L].write(f'{uid}\t{j}\t{L}\t{t}\tadded\t\n')
for L in TL: places[L].close()
# ---- per word ----
S = {}
for L in TL:
    rows = []; st = collections.Counter()
    for w, us in wu[L].items():
        if not content('ja', w): continue
        full = sorted(t for t, kk in CAND[L].get(w, {}).items() if kk == 'full')
        part = sorted(t for t, kk in CAND[L].get(w, {}).items() if kk == 'partial')
        confirmed = any(PAIR[L][(w, t)][3] == 'confirmed' for t in CAND[L].get(w, {}))
        if len(us) >= 3: status = 'no mirror' if not full else ('split' if len(full) >= 2 else 'mirrored')
        else: status = ('split' if len(full) >= 2 else 'mirrored' if full else 'no mirror') if confirmed else 'cannot tell'
        st[status] += 1
        c = lab[L].get(w, {}); n = sum(c.values()) or 1
        rows.append([w, len(us), status, ' | '.join(full), ' | '.join(part)] + [round(c.get(x, 0) / n, 3) for x in ('mirrored', 'lumped', 'other rendering', 'dropped')] + [sum(c.values())])
    rows.sort(key=lambda r: -r[1])
    with open(os.path.join(OUT, f'words_{L}.tsv'), 'w', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n')
        wr.writerow(['ja_word', 'units', 'status', 'full_members', 'partial_members', 'share_mirrored', 'share_lumped', 'share_other_rendering', 'share_dropped', 'uses_labelled'])
        wr.writerows(rows)
    with open(os.path.join(OUT, f'mirrors_{L}.tsv'), 'w', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n')
        wr.writerow(['ja_word', 'translation', 'units_linked', 'forward', 'back', 'route', 'member'])
        for (w, t), v in sorted(PAIR[L].items(), key=lambda x: -x[1][0]): wr.writerow([w, t, *v, CAND[L][w][t]])
    tot = collections.Counter()
    for c in lab[L].values(): tot.update(c)
    S[L] = {'lines': sum(1 for x in LINES if L in x[3]), 'candidates': len(PAIR[L]),
            'routes': dict(collections.Counter(v[3] for v in PAIR[L].values())),
            'members': dict(collections.Counter(CAND[L][w][t] for (w, t) in PAIR[L])),
            'ja content words': dict(st), 'labels on ja content-word uses': dict(tot), 'added (translated content-word uses)': sum(added[L].values()),
            'no mirror, most units': [r[0] for r in rows if r[2] == 'no mirror'][:30],
            'split, most units': [(r[0], r[3]) for r in rows if r[2] == 'split'][:15],
            'added, most used': [w for w, n in added[L].most_common(25)]}
    print(L, json.dumps(S[L], ensure_ascii=False)[:600], flush=True)
WU = {L: {w: len(us) for w, us in wu[L].items()} for L in TL}
with gzip.open(os.path.join(OUT, 'mirrors.pkl.gz'), 'wb') as fh:
    pickle.dump({'CAND': {L: dict(CAND[L]) for L in TL}, 'PAIR': PAIR, 'WU': WU, 'occ': {L: dict(occ[L]) for L in TL},
                 'occu': {L: dict(occu[L]) for L in TL}, 'games': games}, fh, protocol=5)
json.dump(S, open(os.path.join(OUT, 'step51-52.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', flush=True)
