"""(new, 12-28) How often a word form is a function word and how often an ordinary one (mine, will, son, Gene) in general text. The general corpus counts
such a form once; its sentences are not on the branch, but its example sentences are (general_corpus/examples_<lang>.tsv.gz, about 100,000 a language).
Here ../content_readings.py reads every such form in them. general_rates.py divides the general corpus's uses in these shares, per source where a
source has 30 or more. An estimate, until the general corpus itself is counted with these rules.
Output inputs/content_shares.tsv. Usage: content_shares.py"""
import os, sys, csv, gzip, collections, unicodedata, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import config as C, twoforms as TF, content_readings as CR
from toklib import toks_latin, prenorm
SRC = ['encyclopedia', 'news', 'books', 'web']; out = []; random.seed(5)
for L in ('en', 'fr', 'de'):
    N = collections.defaultdict(collections.Counter); seen = set(); ex = collections.defaultdict(list)
    for r in csv.DictReader(gzip.open(os.path.join(C.GC, f'examples_{L}.tsv.gz'), 'rt', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        s = r['sentence']
        if s in seen: continue
        seen.add(s); ts = toks_latin(s, L)
        if not any(t[1] in CR.FORMS[L] for t in ts): continue
        st = TF.marks(L, unicodedata.normalize('NFKC', prenorm(s, L)), ts)
        for i, t in enumerate(ts):
            if t[1] in CR.FORMS[L] and not t[2]:
                w = TF.decide(L, ts, i, st) or ''; N[t[1], r['source']][w] += 1; ex[t[1], w].append(' '.join(x[0] for x in ts[max(0, i - 6):i]) + ' >' + t[0] + '< ' + ' '.join(x[0] for x in ts[i + 1:i + 6]))
    print('==', L, len(seen))
    for w in sorted(CR.FORMS[L]):
        c = collections.Counter()
        for s in SRC:
            c += N[w, s]
            for y, n in sorted(N[w, s].items()): out.append((L, w, s, y, n))
        print(w, dict(c), '|', ' ~ '.join(random.sample(ex[w, y], min(5, len(ex[w, y])))[:0] if False else ' ~ '.join(f'[{y}] ' + e for y in c if y for e in random.sample(ex[w, y], min(4, len(ex[w, y])))) for _ in (0,)))
with open(os.path.join(C.HERE, 'inputs', 'content_shares.tsv'), 'w', encoding='utf-8', newline='') as fh:
    wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow(['language', 'form', 'source', 'counts_as', 'uses']); wr.writerows(out)
