"""Korean and Chinese versions of every type line (12-21): map each line id (cid) back to its game and message ID
(corpus_types/line_types.tsv) and read the same message's ko, zh-Hans and zh-Hant text from PokéCorpus.
Run with PYTHONHASHSEED=0 (line ids use Python's hash, as in shuffle_test.py). Output: align/line_extra.pkl"""
import csv, collections, pickle, sys
sys.path.insert(0, '/home/claude/types')
from load import load
TYPES = ['Normal', 'Fire', 'Water', 'Grass', 'Electric', 'Ice', 'Fighting', 'Poison', 'Ground', 'Flying', 'Psychic', 'Bug',
         'Rock', 'Ghost', 'Dragon', 'Dark', 'Steel', 'Fairy']
rows = list(csv.reader(open('/home/claude/types/corpus_types/line_types.tsv', encoding='utf-8'), delimiter='\t'))[1:]
by_type = collections.defaultdict(list)
for r in rows: by_type[r[0]].append(r)
src = {}
for t in TYPES:
    d = f'/home/claude/types/corpus_types/{t}'
    cols = {l: open(f'{d}/{l}_text.txt', encoding='utf-8').read().split('\n') for l in ['qid', 'en', 'fr', 'de', 'ja']}
    seen = collections.Counter(); n = -1
    for i, q in enumerate(cols['qid']):
        q = q.strip()
        if not q: continue
        n += 1
        txt = tuple(cols[l][i].strip() for l in ['en', 'fr', 'de', 'ja'])
        base = (q.rsplit('_', 1)[0],) + txt
        k = seen[base]; seen[base] += 1
        cid = f'{q.rsplit("_", 1)[0]}#{abs(hash(base)) % 10**12}#{k}'
        r = by_type[t][i]
        src.setdefault(cid, (r[2], r[4]))
games = sorted({g for g, m in src.values()})
texts = {}
for g in games:
    try: texts[g] = load(g, langs=('ko', 'zh-Hans', 'zh-Hant'))
    except FileNotFoundError: texts[g] = {}
out = {}
for cid, (g, mid) in src.items():
    v = texts.get(g, {}).get(mid) or {}
    out[cid] = {'game': g, 'mid': mid, 'ko': v.get('ko') or '', 'zh-Hans': v.get('zh-Hans') or '', 'zh-Hant': v.get('zh-Hant') or ''}
pickle.dump(out, open('/home/claude/types/align/line_extra.pkl', 'wb'))
c = collections.Counter()
for v in out.values():
    c['lines'] += 1; c['ko'] += bool(v['ko'].strip()); c['zh'] += bool(v['zh-Hans'].strip() or v['zh-Hant'].strip())
print(dict(c))
