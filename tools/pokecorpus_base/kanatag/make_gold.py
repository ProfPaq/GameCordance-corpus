"""Training lines of the kana tagger: the lines the newer games (Black and White to Legends: Arceus) give both in kana and
with kanji. The words of the kanji line, laid over the kana line, show how the kana line is to be read.
Output <BUILD>/kanatag/gold.pkl: [(kana text without spaces, positions after a space, [(start, end, word, lc, rc,
written with kanji in the kanji line?)], the English line in small letters) or None], in a fixed random order; the first 4,000 are kept for the test.
The words written in kana in both lines take the dictionary form the base had for them (<OLD>, an earlier build, given as
argument; without it the tokenizer's); make_dict.py decides which of these are sure."""
import collections, gzip, os, pickle, random, re, sys, unicodedata
import MeCab, unidic_lite
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OLD = sys.argv[1] if len(sys.argv) > 1 else None; sys.argv = sys.argv[:1]
import config as C
import freq as F
from toklib import preclean
KANA_ONLY = {'RedBlue', 'Yellow', 'GoldSilver', 'Crystal', 'Stadium2', 'RubySapphire', 'Emerald', 'FireRedLeafGreen',
             'DiamondPearl', 'Platinum', 'HeartGoldSoulSilver', 'Ranch', 'Box', 'DreamRadar'}
KANJI = re.compile(r'[\u4e00-\u9fff々]'); KAN = re.compile(r'[\u4e00-\u9fff々〆ヶ]')
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'\\[a-z]|\[[^\]]*\]|\{[^}]*\}|<[^>]*>', '', s)
    return re.sub(r'[\s、。,.!?！？・…「」『』（）()ー~〜―-]', '', s)
def hira(x): return ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in x)
M = MeCab.Model(f'-d {unidic_lite.DICDIR} -r /dev/null'); T = M.createTagger()   # the model has to stay in memory
def tag(t):
    n = T.parseToNode(t); out = []
    while n:
        if n.surface:
            f = n.feature.split(',')
            out.append((n.surface, n.lcAttr, n.rcAttr, f[7].split('-')[0] if len(f) > 7 else n.surface, f[17] if len(f) > 17 else ''))
        n = n.next
    return out
def nospace(t):
    s, sp = [], set()
    for c in unicodedata.normalize('NFKC', t).replace('・', '、'):
        if c.isspace(): sp.add(len(s))
        else: s.append(c)
    return ''.join(s), sp
seen = {}
for g in C.ORDER:
    if g in KANA_ONLY or not os.path.exists(C.p('messages', f'{g}.pkl.gz')): continue
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        if 'ja' in t and 'ja-Hrkt' in t and KANJI.search(t['ja']) and not KANJI.search(t['ja-Hrkt']):
            k = norm(t['ja-Hrkt'])
            if len(k) >= 6 and k not in seen: seen[k] = (g, uid, F.clean(preclean(t['ja-Hrkt'])), F.clean(preclean(t['ja'])), F.clean(preclean(t.get('en', ''))).lower())
L = list(seen.values()); random.seed(7); random.shuffle(L)
cur = {}
def finals(g, uid):
    if not OLD: return []
    if g not in cur:
        cur.clear()
        cur[g] = [pickle.load(gzip.open(os.path.join(OLD, *p, f'{g}.pkl.gz'))) for p in (('tok',), ('forms', 'ja'))]
    tk, fj = cur[g]
    return [(x[0], f) for x, f in zip(tk.get(uid, {}).get('ja', ()), fj[uid][0])] if uid in fj else []
res = [None] * len(L); st = collections.Counter()
for i in sorted(range(len(L)), key=lambda i: L[i][0]):
    g, uid, ka, kj, en = L[i]
    kana, sp = nospace(ka); toks = tag(unicodedata.normalize('NFKC', kj).replace('・', '、'))
    lem = [t[3] for t in toks]; p = 0; old = finals(g, uid)
    for k, t in enumerate(toks):                       # the base's forms, word by word
        for q in range(p, min(p + 4, len(old))):
            if unicodedata.normalize('NFKC', old[q][0]) == t[0]:
                if '〈' not in old[q][1]: lem[k] = old[q][1]
                p = q + 1; break
    items, k = [], 0
    def rd(t): return hira(t[4]) if KAN.search(t[0]) and t[4] not in ('', '*') else t[0]
    while k < len(toks):
        j = k + 1
        while j < len(toks) and lem[j] == '': j += 1     # joined by the kana fix
        if j - k > 1 and all(KAN.search(t[0]) for t in toks[k:j]):   # kanji compounds stay as UniDic cuts them
            items += [(rd(t), t[3], t[1], t[2], 1) for t in toks[k:j]]
        else:
            s, lc, rc, l0, kn = toks[k]; one = j - k == 1
            items.append((''.join(rd(t) for t in toks[k:j]), lem[k] or l0, lc if one else -1, rc if one else -1, int(any(KAN.search(t[0]) for t in toks[k:j]))))
        k = j
    pos, path, ok, k = 0, [], True, 0
    while k < len(items):
        y, l, lc, rc, wr = items[k]
        if kana.startswith(y, pos): path.append((pos, pos + len(y), l, lc, rc, wr)); pos += len(y); k += 1; continue
        nxt = items[k + 1][0] if k + 1 < len(items) else None      # another reading: up to where the next words go on
        nx2 = nxt + items[k + 2][0] if k + 2 < len(items) else nxt
        if nxt is None: e = len(kana) if 0 < len(kana) - pos <= 8 else None
        else: e = next((e for e in range(pos + 1, min(pos + 9, len(kana))) if kana.startswith(nx2 if len(nx2) > 1 else nxt, e)), None)
        if e is None: ok = False; break
        path.append((pos, e, l, lc, rc, wr)); st['another reading'] += 1; pos = e; k += 1
    ok = ok and pos == len(kana); st['lines' if ok else 'lines that do not fit'] += 1
    if ok: res[i] = (kana, sp, path, en)
os.makedirs(C.p('kanatag'), exist_ok=True)
pickle.dump(res, open(C.p('kanatag', 'gold.pkl'), 'wb'), protocol=5)
print(len(L), dict(st))
