"""Step 1.5 (12-22, user: "Do these next."): kanji compounds the tokenizer split count whole. Two or three neighbouring
tokens whose written forms are all kanji count as one word when the joined form is a JMdict headword (jamdict, strict
lookup). Longest join first. Step 1.6: the four kana tokens whose votes split between two different words (two votes
each, kana_relabel check of 12-22) count under both words. Output align/compound_map.json {line: [[pos, from, to|null]]}
and align/both_map.json {line: [[pos, word kept, word added]]}; applied by rebuild5.py after the kana map."""
import pickle, json, re, collections
from jamdict import Jamdict
A = '/home/claude/types/align/'
ja = pickle.load(open(A + 'ja.pkl', 'rb')); surf = pickle.load(open(A + 'ja_surf.pkl', 'rb'))
km = json.load(open(A + 'kana_map.json'))
KANJI = re.compile(r'^[\u4e00-\u9fff々]+$')
jd = Jamdict(); cache = {}
def head(s):
    if s not in cache: cache[s] = bool(jd.lookup(s, strict_lookup=True).entries)
    return cache[s]
out = collections.defaultdict(list); n = collections.Counter()
for q, seq in ja.items():
    sf = surf.get(q) or []
    taken = {c[0] for c in km.get(q, ())}
    i = 0
    while i < len(seq):
        done = False
        for L in (3, 2):
            idx = range(i, i + L)
            if i + L > len(seq) or any(j in taken or j >= len(sf) or not KANJI.match(sf[j] or '') or '〈' in seq[j] for j in idx): continue
            s = ''.join(sf[j] for j in idx)
            if head(s):
                out[q].append([i, seq[i], s]); out[q] += [[j, seq[j], None] for j in idx[1:]]
                n[s] += 1; i += L; done = True; break
        if not done: i += 1
json.dump(out, open(A + 'compound_map.json', 'w'), ensure_ascii=False)
BOTH = {('dex-0767.SunMoon', '後'): '跡', ('move-00008.LegendsZA', '凍る'): '氷',
        ('move-00058.LegendsZA', '凍る'): '氷', ('move-00059.LegendsZA', '凍る'): '氷'}
both = collections.defaultdict(list)
for q, seq in ja.items():
    for i, w in enumerate(seq):
        k = BOTH.get((q.split('#')[0], w))
        if k and (surf[q][i] in ('あと', 'こおり')): both[q].append([i, w, k])
json.dump(both, open(A + 'both_map.json', 'w'), ensure_ascii=False)
print('compounds joined:', sum(n.values()), 'kinds:', len(n)); print(n.most_common(40)); print('both:', sum(map(len, both.values())))
