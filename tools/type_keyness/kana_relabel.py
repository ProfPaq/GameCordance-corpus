"""Japanese words the tokenizer got wrong in kana (12-21). Output: align/kana_map.json {line id: [[position, from, to or null]]}
and align/kana_map_log.json. Applied by rebuild5.py after every other Japanese fix (position by position in the aligned
sequences of align/ja.pkl, which keep the tokenizer's own words).

Evidence for a word k at a kana occurrence ("votes"; at most one per language):
- English, French, German, Korean: a word aligned to the occurrence (eflomal, grow-diag-final-and) is a main translation of k
  where k is written in kanji (aligned in >= 2 evolution lines or moves and >= 20 % of them). For readings of three kana or
  more, a word of the line that is aligned to no other Japanese word also counts. German compounds count by their first or
  last part (Regenguss -> Regen). Korean also votes when its line holds k's Sino-Korean reading (k of two kanji or more).
- Chinese: the line (Simplified or Traditional) holds k's characters.
- Japanese context: a word within two tokens of the occurrence is one that stands within two tokens of k where k is written in
  kanji (in >= 2 units), and not one that stands near the token's own word; words found in more than 2 % of lines don't count.
Passes, on tokens whose written form has no kanji:
1. Kana spellings of one word count under the kanji word everywhere (hand table SPELL, like ツメ -> 爪 before).
2. Split compounds: two or three neighbouring kana tokens whose joined kana is exactly the reading of a word of two or more
   kanji (written in kanji in >= 2 units) and stands together in the line become that word, with >= 2 votes
   (aligned words of the pieces, Korean, Chinese). Overlaps: most votes first, then the longer join.
3. Homophones: a token takes another word with the same reading, or read exactly as the token is written, that fits its kana, with >= 2 votes, more than the token's
   own word, and no tie. Not candidates: the same kanji with other okurigana (inflections), and words sharing main
   translations in two languages (spellings of one word such as 足/脚); near-synonyms tied with each other: the one written
   in kanji in more units.
4. The same sentence elsewhere: an untouched token, or run of two or three tokens, with the same kana and the same written
   words three on each side as a decided one takes the same decision (reprints among the kana-only games); contexts
   decided two ways are skipped."""
import pickle, json, collections, re, io, contextlib, fugashi, hanja
from opencc import OpenCC
A = '/home/claude/types/align/'
ja = pickle.load(open(A + 'ja.pkl', 'rb')); surf = pickle.load(open(A + 'ja_surf.pkl', 'rb'))
JT = pickle.load(open(A + 'ja_text.pkl', 'rb'))
LS = ('en', 'fr', 'de', 'ko')
S = {L: pickle.load(open(A + f'{L}.pkl', 'rb')) for L in LS}
LK = {L: pickle.load(open(A + f'links_ja-{L}.pkl', 'rb')) for L in LS}
EX = pickle.load(open(A + 'line_extra.pkl', 'rb'))
unit_of = pickle.load(open(A + 'pairtab.pkl', 'rb'))['unit_of']
_src = open('/home/claude/types/final_lists5.py').read(); _ns = {}
with contextlib.redirect_stdout(io.StringIO()): exec(_src[:_src.find("order=[")], _ns)
FUNC = dict(_ns['FUNC'])
FUNC['ko'] = {'하다', '있다', '되다', '없다', '않다', '것', '수', '때', '등', '중', '더', '또', '잘', '못', '안', '이', '그', '저', '좀'}
KAN = re.compile(r'[\u4e00-\u9fff々]')
SPELL = {'キバ': '牙', 'ミツ': '蜜', 'リツ': '率', 'ぶつり': '物理', 'ナツ': '夏', 'ミキ': '幹', 'オノ': '斧', 'カコ': '過去',
         'カノウ': '可能', 'ヒカル': '光る', 'ゼンシン': '全身', 'フブキ': '吹雪', 'メス': '雌'}
SURF_SPELL = {('バイ', 'ばい'): '倍'}   # hiragana ばい is 倍; katakana バイ is バイ菌 (germs)
al = {L: collections.defaultdict(set) for L in LS}
linked = {L: collections.defaultdict(collections.Counter) for L in LS}
for L in LS:
    for q, links in LK[L].items():
        for i, j in links: al[L][(q, i)].add(S[L][q][j]); linked[L][q][j] += 1
ku = collections.defaultdict(set); kp = {L: collections.defaultdict(set) for L in LS}
for q, seq in ja.items():
    sf = surf.get(q) or [''] * len(seq)
    for i, (w, s) in enumerate(zip(seq, sf)):
        if not KAN.search(s or ''): continue
        u = unit_of[q]; ku[w].add(u)
        for L in LS:
            for t in al[L][(q, i)]: kp[L][(w, t)].add(u)
prof = collections.defaultdict(lambda: {L: set() for L in LS})
for L in LS:
    for (w, t), us in kp[L].items():
        if len(us) >= 2 and len(us) >= 0.2 * len(ku[w]) and t not in FUNC.get(L, ()): prof[w][L].add(t)
tg = fugashi.Tagger()
def reading(w):
    toks = list(tg(w))
    return ''.join((getattr(t.feature, 'lForm', None) or t.surface) for t in toks) if toks else None
read, same = {}, collections.defaultdict(set)
for w in {w for seq in ja.values() for w in seq}:
    if (len(w) < 2 and not KAN.search(w)) or w in FUNC.get('ja', ()) or '〈' in w: continue
    r = reading(w)
    if r and len(r) >= 2: read[w] = r; same[r].add(w)
def kata(x):
    return ''.join(chr(ord(c) + 96) if '\u3041' <= c <= '\u3096' else c for c in x)
VOICED = dict(zip('ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ', 'カキクケコサシスセソタチツテトハヒフヘホハヒフヘホ'))
def fits(surface, r):
    s = kata(surface)
    if s and r and s[0] != r[0] and VOICED.get(s[0]) == r[0]: s = r[0] + s[1:]   # rendaku (こ|ざかな)
    return s == r or (len(r) >= 2 and s.startswith(r[:-1]) and len(s) <= len(r) + 2)
t2s = OpenCC('t2s')
JP2S = dict(zip('気巣仮鉄竜歩沢浜黒図応戦単弾獣蔵拡関発売読楽薬様権鉱粋砕帯霊険験銭対斉剤済営栄労実処総臓脳悩絵縁継続緑縄鳴塩層歳児揺稲乗剣検伝転軽経圧囲壊拠挙価巻涙焼暁蛍覚観歓勧収従渋獲穫広両満闘亀県変芸亜悪圏渓隠穏曽姫郷聴徳髪抜仏辺弁舗黙訳瀬頼覧隣塁譲醸錠壌',
                '气巢假铁龙步泽滨黑图应战单弹兽藏扩关发卖读乐药样权矿粹碎带灵险验钱对齐剂济营荣劳实处总脏脑恼绘缘继续绿绳鸣盐层岁儿摇稻乘剑检传转轻经压围坏据举价卷泪烧晓萤觉观欢劝收从涩获获广两满斗龟县变艺亚恶圈溪隐稳曾姬乡听德发拔佛边辩铺默译濑赖览邻垒让酿锭壤'))
def zh_has(k, q):
    if not KAN.search(k): return 0
    e = EX.get(q) or {}
    z = t2s.convert((e.get('zh-Hans') or '') + ' ' + (e.get('zh-Hant') or ''))
    return int(bool(z.strip()) and ''.join(JP2S.get(c, c) for c in t2s.convert(k)) in z)
def hanja_has(k, q):
    if len(k) < 2 or not all(KAN.match(c) for c in k): return False
    ko = (EX.get(q) or {}).get('ko') or ''
    return bool(ko.strip()) and hanja.translate(k, 'substitution') in ko
_free = {}
def free(L, q, idx):
    key = (L, q, tuple(idx))
    if key not in _free:
        own = collections.Counter(j for i, j in LK[L].get(q, ()) if i in idx)
        _free[key] = {t for j, t in enumerate(S[L].get(q, ())) if linked[L][q][j] == own[j]}
    return _free[key]
def match(L, words, p):
    if words & p: return True
    if L == 'de':
        return any(t.startswith(x) or t.endswith(x) for t in words for x in p if len(x) >= 4 and len(t) > len(x))
    return False
def votes(k, q, idx, use_free, cur=None):
    v, how = 0, []
    if ctx_vote(k, cur or k, q, idx): v += 1; how.append('ja')
    for L in LS:
        a = set().union(*(al[L][(q, i)] for i in idx))
        if match(L, a, prof[k][L]) or (use_free and match(L, free(L, q, idx), prof[k][L])) or (L == 'ko' and hanja_has(k, q)):
            v += 1; how.append(L)
    if zh_has(k, q): v += 1; how.append('zh')
    return v, how
# Japanese neighbours of each word where it is written in kanji
_lines_with = collections.Counter(w for seq in ja.values() for w in set(seq))
COMMON = {w for w, n in _lines_with.items() if n > 0.02 * len(ja)} | set(FUNC.get('ja', ()))
_nb = collections.defaultdict(set)
for q, seq in ja.items():
    sf = surf.get(q) or [''] * len(seq)
    for i, (w, s) in enumerate(zip(seq, sf)):
        if not KAN.search(s or ''): continue
        for x in seq[max(0, i - 2):i] + seq[i + 1:i + 3]:
            if x not in COMMON and x != w: _nb[(w, x)].add(unit_of[q])
nprof = collections.defaultdict(set)
for (w, x), us in _nb.items():
    if len(us) >= 2: nprof[w].add(x)
def ctx_vote(k, cur, q, idx):
    seq = ja[q]; i0, i1 = min(idx), max(idx)
    around = {x for x in seq[max(0, i0 - 2):i0] + seq[i1 + 1:i1 + 3] if x not in COMMON}
    return bool(around & nprof[k]) and not (k != cur and around & nprof[cur])
def near(a, b):
    return sum(bool(prof[a][L] & prof[b][L]) for L in LS) >= 2
rk, byprefix = {}, collections.defaultdict(set)
for k in ku:
    if len(ku[k]) >= 2 and len(KAN.findall(k)) >= 2:
        r = reading(k)
        if r and len(r) >= 3: rk[k] = r; byprefix[r[:2]].add(k)
out = collections.defaultdict(list)
log = collections.Counter(); kind = {}; ex = collections.defaultdict(list); bylang = collections.defaultdict(collections.Counter)
def note(key, how, q, ctx, langs):
    log[key] += 1; kind[key] = how
    for L in langs: bylang[how][L] += 1
    bylang[how]['without ko/zh < 2'] += int(len([L for L in langs if L not in ('ko', 'zh')]) < 2)
    bylang[how]['without ja < 2'] += int(len([L for L in langs if L != 'ja']) < 2)
    if len(ex[key]) < 3: ex[key].append({'line': q.split('#')[0], 'kana': ctx, 'votes': langs})
if __name__ == '__main__':
    for q, seq in ja.items():
        sf = surf.get(q) or [''] * len(seq)
        used = set()
        for i, (w, s) in enumerate(zip(seq, sf)):
            if s and not KAN.search(s) and (w in SPELL or (w, s) in SURF_SPELL):
                k = SPELL.get(w) or SURF_SPELL[(w, s)]
                out[q].append([i, w, k]); used.add(i); log[(w, k)] += 1; kind[(w, k)] = 'spelling'
        cand = []
        for n in (3, 2):
            for i in range(len(seq) - n + 1):
                idx = range(i, i + n)
                parts = [sf[j] or '' for j in idx]
                if any(not p or KAN.search(p) or j in used or '〈' in seq[j] for p, j in zip(parts, idx)): continue
                joined = ''.join(parts)
                if joined not in JT.get(q, ''): continue
                sj = kata(joined)
                for k in byprefix.get(sj[:2], ()):
                    if k in seq[i:i + n] or sj != rk[k]: continue
                    v, how = votes(k, q, list(idx), False)
                    if v >= 2: cand.append((v, n, i, k, how))
        for v, n, i, k, how in sorted(cand, key=lambda c: (-c[0], -c[1], c[2])):
            idx = range(i, i + n)
            if any(j in used for j in idx): continue
            used.update(idx)
            out[q].append([i, seq[i], k])
            for j in idx[1:]: out[q].append([j, seq[j], None])
            note(('+'.join(seq[i:i + n]), k), 'join', q, '|'.join(sf[j] for j in idx), how)
        for i, (w, s) in enumerate(zip(seq, sf)):
            if i in used or not s or KAN.search(s) or '〈' in w or w in FUNC.get('ja', ()): continue
            pool = (same[read[w]] if w in read else set()) | same.get(kata(s), set())   # also words read exactly as written
            cands = [k for k in pool if k != w and k in ku and len(ku[k]) >= 2
                     and not (KAN.search(w) and set(KAN.findall(k)) == set(KAN.findall(w)))
                     and not near(w, k) and fits(s, read[k])]
            if not cands: continue
            uf = len(read.get(w) or kata(s)) >= 3
            own = votes(w, q, [i], uf, w)[0]
            sc = sorted(((*votes(k, q, [i], uf, w), k) for k in cands), key=lambda x: -x[0])
            top = [x for x in sc if x[0] == sc[0][0]]
            if len(top) > 1 and all(near(a[2], b[2]) for a in top for b in top if a is not b):
                top = [max(top, key=lambda x: len(ku[x[2]]))]
            if sc[0][0] >= 2 and sc[0][0] > own and len(top) == 1:
                v, how, k = top[0]
                out[q].append([i, w, k])
                note((w, k), 'homophone', q, s, how)
    # 4. the same sentence elsewhere: an untouched kana token (or run of tokens) with the same written words around it
    #    (three on each side) as a decided one takes the same decision (reprints among the kana-only games)
    def ctxkey(q, i0, i1):
        sf = surf.get(q) or []
        left, right = sf[max(0, i0 - 3):i0], sf[i1 + 1:i1 + 4]
        if sum(bool(x) for x in left + right) < 4: return None
        return (tuple(ja[q][i0:i1 + 1]), tuple(sf[i0:i1 + 1]), tuple(left), tuple(right))
    dec, clash = {}, set()
    for q, ch in out.items():
        ch = sorted(ch); i = 0
        while i < len(ch):
            j = i
            while j + 1 < len(ch) and ch[j + 1][2] is None and ch[j + 1][0] == ch[j][0] + 1: j += 1
            if kind.get((ch[i][1], ch[i][2])) != 'spelling':
                key = ctxkey(q, ch[i][0], ch[j][0])
                if key:
                    val = tuple((c[1], c[2]) for c in ch[i:j + 1])
                    if dec.get(key, val) != val: clash.add(key)
                    dec[key] = val
            i = j + 1
    prop = collections.Counter()
    for q, seq in ja.items():
        taken = {c[0] for c in out.get(q, ())}
        for i in range(len(seq)):
            for n in (3, 2, 1):
                if i + n > len(seq) or any(j in taken for j in range(i, i + n)): continue
                key = ctxkey(q, i, i + n - 1)
                if not key or key not in dec or key in clash: continue
                for j, (a, b) in enumerate(dec[key]):
                    out[q].append([i + j, a, b])
                taken.update(range(i, i + n))
                a, b = dec[key][0]
                k2 = ('+'.join(x for x, _ in dec[key]), b) if n > 1 else (a, b)
                log[k2] += 1; prop[kind.get(k2, 'homophone' if n == 1 else 'join')] += 1
                kind.setdefault(k2, 'homophone' if n == 1 else 'join')
                break
    print('same sentence elsewhere:', dict(prop))
    json.dump(out, open(A + 'kana_map.json', 'w'), ensure_ascii=False)
    rows = [{'from': a, 'to': b, 'how': kind[(a, b)], 'reading': read.get(a) or rk.get(b), 'n': n, 'examples': ex[(a, b)]}
            for (a, b), n in log.most_common()]
    json.dump(rows, open(A + 'kana_map_log.json', 'w'), ensure_ascii=False, indent=1)
    for h in ('spelling', 'join', 'homophone'):
        rr = [r for r in rows if r['how'] == h]
        print(h, sum(r['n'] for r in rr), 'occurrences,', len(rr), 'kinds;', dict(bylang[h]))
