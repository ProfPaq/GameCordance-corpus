"""Dictionary and training files of the kana tagger: <BUILD>/kanatag/{dict.tsv, ids.pkl, train.txt, test.txt}.

Dictionary. Every entry of UniDic (unidic-lite), and for every entry spelled with kanji the same word spelled in kana
(さいきょう for 最強: UniDic lists such words with their kanji spelling only, and cuts the kana spelling in two: 際 + 今日).
Words are taken up in kana when the games' kanji lines use them or the general corpus has them at 0.1 per million or more.
Cost: UniDic's own, plus 700 x log(rate in the general corpus / rate in the games' kanji lines), smoothed with 10,000 words
of the general corpus, and never more than 1,000 above UniDic's; 2,000 more for a noun, adverb or interjection of one kana letter (あー, んー: they cut words into pieces).

Sure words. In the training lines a word written in kana in both versions is only as good as the tokenizer's reading of it.
judge() keeps its dictionary form when the games write that word with kanji too, read the same way (at least a quarter of
that spelling's kanji cases), or when the games write the spelling in kana at least as often as with any kanji (する, いる,
こと); for katakana,
when the translations agree with it (ja_agree.tsv) or tables/legit_kata.txt lists it, else the word stays as written (a name:
ミアレ is not 御生, アララギ not 蘭). tables/other_kata.txt holds corrections read by hand; "?" there, and all other cases, leave
the word open: the training then binds only the words around it. tables/gloss_words.tsv: homophones told apart by the English
line; tables/cut_words.txt: words the tokenizer cuts in two where they stand in kana."""
import collections, csv, math, os, pickle, re, struct, sys
import MeCab, numpy as np, unidic_lite
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import config as C
K = lambda *a: C.p('kanatag', *a)
MU, ONE = 1e4, 2000.0
CAP = float(os.environ.get('KT_CAP', 1000))     # no word gets dearer than this for not being in the training lines (海月, 土竜)
KAN = re.compile(r'[\u4e00-\u9fff々〆ヶ]'); KATA = re.compile(r'^[\u30a1-\u30fa\u30fc-\u30ff]+$'); HIRA = re.compile(r'[ぁ-ゖ]')
def hira(x): return ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in x)
def iskana(c): return '\u30a1' <= c <= '\u30fa' or '\u30fc' <= c <= '\u30ff' or '\u3041' <= c <= '\u3096'
def unidic():
    """(surface, left id, right id, cost, features) of every entry, by walking the double array of sys.dic"""
    b = open(unidic_lite.DICDIR + '/sys.dic', 'rb').read()
    dsize, tsize, fsize = struct.unpack('<10I', b[:40])[6:9]
    A = np.frombuffer(b, dtype=np.int32, count=dsize // 4, offset=72).reshape(-1, 2)
    base = A[:, 0]; check = A[:, 1].astype(np.uint32).astype(np.int64)
    tk = 72 + dsize; T = b[tk:tk + tsize]; X = b[tk + tsize: tk + tsize + fsize]
    order = np.argsort(check, kind='stable'); cs = check[order]; st = [(int(base[0]), b'')]
    while st:
        v, key = st.pop()
        for p in order[np.searchsorted(cs, v, 'left'):np.searchsorted(cs, v, 'right')].tolist():
            c = p - v
            if c == 0 and base[p] < 0:
                val = -int(base[p]) - 1
                for j in range(val >> 8, (val >> 8) + (val & 0xff)):
                    lc, rc, pos, wc, fo, comp = struct.unpack_from('<HHHhII', T, 16 * j)
                    yield key.decode('utf8'), lc, rc, wc, X[fo:X.index(b'\0', fo)].decode('utf8')
            elif 0 < c <= 256: st.append((int(base[p]), key + bytes([c - 1])))
UD = list(unidic()); print('UniDic entries', len(UD), flush=True)
ID = {}
for s, lc, rc, wc, ft in UD:
    f = ft.split(','); v = f'{lc},{rc}'
    if any(not iskana(c) for c in s): ID.setdefault((s, f[7], f[0], f[1], f[5]), v)
    ID.setdefault((f[0], f[1]), v)
pickle.dump(ID, open(K('ids.pkl'), 'wb'), protocol=5)
def pairs(f): return {tuple(x.split(':')) for x in open(os.path.join(HERE, 'tables', f), encoding='utf-8').read().split()}
LEGIT = pairs('legit_kata.txt'); OTHER = {}
for l in open(os.path.join(HERE, 'tables', 'other_kata.txt'), encoding='utf-8'):
    p, t = l.split(); s, w = p.split(':'); OTHER[(s, w)] = s if t == '=' else t
ALWAYS = dict(pairs('kata_words.txt'))      # コレ is 此れ, never as written
AGREE = {tuple(r[:2]): r[2] == '1' for r in csv.reader(open(os.path.join(HERE, 'tables', 'ja_agree.tsv'), encoding='utf-8'), delimiter='\t')}
GP = pickle.load(open(K('gold.pkl'), 'rb'))
from words import CUT, LONGCUT, homophone, cutword
cutn = collections.Counter(); LONG = re.compile(r'[ぁ-ゖ][ーぁぃぅぇぉ]|^[ーぁぃぅぇぉ]')
def mend(kana, sp, path, en):
    """homophones by the English line; words cut in two, where they begin a phrase of the kana line"""
    p = []
    for a, b, w, lc, rc, k in path:
        if not k:
            w2 = homophone(kana[a:b], w, en)
            if w2: w, lc, k = w2, -1, 1; cutn['homophone'] += 1
        p.append((a, b, w, lc, rc, k))
    for i in range(len(p) - 1):                         # すみません is 済む, not 住む
        if not p[i][5] and kana[p[i][0]:p[i][1]] in ('すみ', 'すい', 'すん') and kana.startswith(('ませ', 'まへ', 'まし'), p[i][1]) and p[i][2] in ('済む', '住む', '澄む', '空く'):
            p[i] = (*p[i][:2], '済む', -1, -1, 1)
    def next_to(j): return 0 < j < len(p) and p[j][0] not in sp and HIRA.match(kana[p[j][0]]) and iskana(kana[p[j][0] - 1])
    for i in range(len(p)):                             # drawn-out speech (しまーす: まー + す): the cuts around the long mark are not taught
        s = kana[p[i][0]:p[i][1]]
        if p[i][5] or not LONG.search(s): continue
        js = {i, i - 1} if s[0] in 'ーぁぃぅぇぉ' else set()
        if s[-1] in 'ーぁぃぅぇぉ' and len(s) <= 2 and next_to(i + 1): js |= {i, i + 1}
        for j in js:
            if 0 <= j < len(p) and not p[j][5]: p[j] = (*p[j][:2], None, -1, -1, 0); cutn['drawn out, open'] += 1
    out, i = [], 0
    while i < len(p):
        a = p[i][0]; hit = None
        if a == 0 or a in sp or not iskana(kana[a - 1]):
            for j in range(i, min(i + 7, len(p))):
                b = p[j][1]
                if p[j][5] or b - a > LONGCUT or any(q in sp for q in range(a + 1, b)): break
                c = cutword(kana[a:b], en)
                if c: hit = (j, b, c)
        if hit and not (hit[0] == i and p[i][2] == hit[2]): out.append((a, hit[1], hit[2], -1, -1, 1)); cutn['cut word'] += 1; i = hit[0] + 1
        else: out.append(p[i]); i += 1
    return out
def joinrun(kana, path, sp):
    """katakana written together is one word (toklib.toks_ja)"""
    out = []
    for a, b, w, lc, rc, k in path:
        if out and KATA.match(kana[a:b]) and KATA.match(kana[out[-1][0]:out[-1][1]]) and out[-1][1] == a and a not in sp:
            p = out[-1]; out[-1] = (p[0], b, kana[p[0]:b], -1, -1, 1)
        else: out.append((a, b, w, lc, rc, k))
    return out
KW = collections.defaultdict(collections.Counter); KC = collections.Counter(); dom = collections.Counter(); PATH = [None] * len(GP)
for i, r in enumerate(GP):
    if not r or len(r[0]) > 400: continue
    PATH[i] = mend(r[0], r[1], joinrun(r[0], r[2], r[1]), r[3])
    for a, b, w, lc, rc, k in PATH[i]:
        s = r[0][a:b]
        if w is None: continue
        if i >= 4000: dom[w] += 1
        if k: KW[hira(s)][w] += 1
        else: KC[(s, w)] += 1
def judge(s, w):
    if (s, w) in OTHER: return None if OTHER[(s, w)] == '?' else OTHER[(s, w)]
    if s in ALWAYS: return ALWAYS[s]
    if not KAN.search(w): return w
    q = KW.get(hira(s), {}); tot = sum(q.values()); c = q.get(w, 0)
    if KATA.match(s):
        if (s, w) in LEGIT or AGREE.get((s, w), c >= 2 and c >= .2 * tot): return w
        return s if len(s) > 1 else None
    if (c and c >= .25 * tot) or KC[(s, w)] >= tot: return w
    return None
verdict = {}; st = collections.Counter()
for (s, w), c in KC.items():
    v = verdict[(s, w)] = judge(s, w); st['open' if v is None else 'kept' if v == w else 'changed'] += c
    if v and v != w: dom[w] -= c; dom[v] += c
print('words written in kana in both lines:', dict(st), dict(cutn), flush=True)
N = sum(dom.values()); gen = {}
for r in csv.DictReader(open(os.path.join(C.GC, 'general_corpus_ja.tsv'), encoding='utf-8'), delimiter='\t'):
    gen[r['word']] = gen.get(r['word'], 0) + float(r['rate_per_million'] or 0) / 1e6
def adj(w, p):
    if p in ('助詞', '助動詞', '補助記号', '記号', '空白'): return 0
    g = max(gen.get(w, 0), 2e-8)
    return min(CAP, -700 * math.log(((max(dom.get(w, 0), 0) + MU * g) / (N + MU)) / g))
best, cache, dropped = {}, {}, set()
def put(s, lc, rc, w, c, f):
    if verdict.get((s, w), w) not in (w, None) or OTHER.get((s, w), w) not in (w, '?') or ALWAYS.get(s, w) != w \
            or KATA.match(s) and KAN.search(w) and (s, w) in AGREE and judge(s, w) != w: dropped.add((s, w)); return
    k = (s, lc, rc, w)
    if k not in best or c < best[k][0]: best[k] = (c, f[0], f[1], f[5], f[6], f[12])
EROW = 'えけせてねへめれげぜでべぺ'; ROUGH = 3000
have = {s for s, *_ in UD}
for s, lc, rc, wc, ft in UD:
    f = ft.split(','); w = f[7].split('-')[0]; p = f[0]
    if (w, p) not in cache: cache[(w, p)] = adj(w, p)
    c = wc + cache[(w, p)]; put(s, lc, rc, w, c + (ONE if len(s) == 1 and iskana(s) and p in ('感動詞', '名詞', '副詞') else 0), f)
    if p in ('形容詞', '助動詞', '接尾辞') and len(s) > 2 and s[-1] in 'えぇー' and s[-2] in EROW:   # つえー, やべー: rough speech, not 杖 + ー
        put(s, lc, rc, w, c - ROUGH, f)
        if s[-1] != 'ー' and s[:-1] + 'ー' not in have: put(s[:-1] + 'ー', lc, rc, w, c - ROUGH, f)
    if KAN.search(s):
        y = f[17] if len(f) > 17 and f[17] not in ('*', '') else f[6]
        if re.fullmatch(r'[ァ-ヺー]+', y) and (dom.get(w, 0) > 0 or gen.get(w, 0) >= 1e-7):
            h = hira(y); put(h, lc, rc, w, c + (ONE if len(h) == 1 else 0), f)
DIG = dict(zip('0123456789', '零一二三四五六七八九')); bysurf = collections.defaultdict(dict)
for (s, lc, rc, w), v in best.items():
    if w not in bysurf[s] or v[0] < bysurf[s][w]: bysurf[s][w] = v[0]
def settle(kana, path, add, rare=frozenset()):
    """the sure words of a line, each a word of the dictionary; words with kanji the kana lines write in katakana, and
    words the kana fix joined that UniDic lacks, go into add"""
    out = []
    for a, b, w, lc, rc, k in path:
        s = kana[a:b]
        if not all(iskana(c) or KAN.match(c) for c in s): continue     # numbers, letters and signs stand one by one
        if not k and w is not None: w = verdict[(s, w)]
        if w is None or (s, w) in rare: continue
        if w not in bysurf.get(s, ()):
            if KATA.match(s) and KAN.search(w) or lc == -1 and w != s: add[(s, w)] += 1
            elif HIRA.search(s):                       # a reading the tokenizer did not expect: 身体 read からだ is 体
                c = [(v, x) for x, v in bysurf.get(s, {}).items() if set(KAN.findall(x)) & set(KAN.findall(w)) or DIG.get(w) == x]
                if not c: continue
                w = min(c)[1]
        out.append((a, b, w))
    return out
add = collections.Counter()
for i, p in enumerate(PATH):
    if p: settle(GP[i][0], p, add)
rare = {x for x, c in add.items() if KATA.match(x[0]) and c < 2}     # one case is a gloss (キング for 覇権), not a spelling
lemid = {}
for (s, lc, rc, w), v in best.items():
    if w not in lemid or v[0] < lemid[w][0]: lemid[w] = (v[0], lc, rc, v)
for (s, w) in set(add) - rare:
    cost, lc, rc, v = lemid.get(w, (6000, 5146, 5146, (6000, '名詞', '普通名詞', '*', '*', '漢')))
    best[(s, lc, rc, w)] = (cost + 700, *v[1:])
for s, w, c in [(s, w, None) for s, (w, rx) in CUT.items()] + [(l.split() + [None])[:3] for l in open(os.path.join(HERE, 'tables', 'more_words.txt'), encoding='utf-8') if l.strip() and l[0] != '#']:
    if w in bysurf.get(s, ()) and c is None: continue
    cost, lc, rc, v = lemid.get(w, (4000, 5146, 5146, (4000, '名詞', '普通名詞', '*', '*', '漢')))
    if w in bysurf.get(s, ()): cost, lc, rc, v = min((v[0], lc, rc, v) for (s2, lc, rc, w2), v in best.items() if s2 == s and w2 == w)
    best[(s, lc, rc, w)] = (int(c) if c else cost, *v[1:])
with open(K('dict.tsv'), 'w', encoding='utf-8') as fh:
    for (s, lc, rc, w), (c, *f) in best.items():
        if '\t' not in s and s.strip(): fh.write('\t'.join(map(str, (s, lc, rc, round(c), w, *f))) + '\n')
n = collections.Counter()
for name, idx in (('train', range(4000, len(GP))), ('test', range(0, 4000))):
    with open(K(f'{name}.txt'), 'w', encoding='utf-8') as fh:
        for i in idx:
            if PATH[i] is None: continue
            p = settle(GP[i][0], PATH[i], collections.Counter(), rare); n[name] += 1; n['words'] += len(p)
            fh.write(GP[i][0] + '\t' + ' '.join(map(str, sorted(GP[i][1]))) + '\t' + ' '.join(f'{a},{b},0,{w}' for a, b, w in p) + '\n')
print('entries', len(best), 'taken out', len(dropped), 'added', len(set(add) - rare), dict(n))
