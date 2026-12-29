"""Trial, 12-29: which of the cases per game (trial_step8_games.tsv) can be set aside by program? Checked against the causes given by reading (trial_step8_read.tsv).
name: the translation has a capital in half or more of its uses in the middle of a sentence (en, fr only: German nouns always have one); set: 40 % or more of the lines stand in one file; alike: half or more of the lines share their first 12 letters of translation with another."""
import os, csv, gzip, glob, pickle, re, collections, runs as R
C = R.C; S = C.p('steps35') + '/'; H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
rows = rd(S + 'trial_step8_games.tsv'); read = rd(H + '/trial_step8_read.tsv'); TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)): TX[q[0]] = q[4]
clean = lambda t: re.sub(r'\W+', ' ', re.sub(r'\{[^}]*\}|<[^>]*>|\\[nrcl]|\[[^\]]*\]|\d', ' ', t or '')).strip()
T = collections.defaultdict(collections.Counter); keep = collections.Counter(); lost = []
for r, z in zip(rows, read):
    us = r['messages'].split(); n = len(us); L = r['language']
    one = collections.Counter(u.rsplit('.', 1)[0] for u in us).most_common(1)[0][1] / n >= .4
    heads = collections.Counter(clean(TX[u].get(L))[:12] for u in us); alike = sum(v for v in heads.values() if v > 1) / n >= .5
    pl = [t for u in us for t in [TX[u].get(L) or ''] ]; w = re.escape(r['translation'].split('/')[0][:4])
    mid = [m[1] for t in pl for m in re.finditer(r'(?<=[a-zà-ÿ,] )(' + w + ')', re.sub(r'\\[nrcl]|\s+', ' ', t), re.I)]
    cap = L != 'de' and len(mid) >= 3 and sum(m[0].isupper() for m in mid) / len(mid) >= .5
    fl = [k for k, v in (('name', cap), ('set', one), ('alike', alike)) if v]; c = z['cause']
    T[c]['set aside' if fl else 'kept'] += 1
    for k in fl: T[c][k] += 1
    if c == 'Wording' and fl: lost.append((r['ja_word'], L, r['translation'], r['member'], fl))
for c, v in T.items(): print(c, dict(v))
print('kept', sum(v['kept'] for v in T.values())); print(*lost, sep='\n')
