"""Japanese words the tokenizer got wrong in kana, over all of PokéCorpus (step 1.3 of drafts/proposed-method.md;
rulebook 5.9a, kana rule of 12-21). The rules of kana_relabel.py (type keyness, 12-21), unchanged, run on every line;
what counted as one evolution line or move there counts as one reprint group here (reprints.py). Only lines whose
Japanese text is Japanese (langid.py) are read.

Evidence for a word k at a kana occurrence ("votes"; at most one per language):
- English, French, German, Korean: a word aligned to the occurrence is a main translation of k where k is written in
  kanji (aligned in >= 2 reprint groups and >= 20 % of k's groups). For readings of three kana or more, a word of the
  line aligned to no other Japanese word also counts. German compounds count by their first or last part. Korean also
  votes when its line holds k's Sino-Korean reading (k of two kanji or more).
- Chinese: the line (Simplified or Traditional) holds k's characters.
- Japanese context: a word within two tokens of the occurrence stands within two tokens of k where k is written in
  kanji (in >= 2 groups), and not near the token's own word; words found in more than 2 % of lines don't count.
Passes, on tokens whose written form has no kanji:
1. Kana spellings of one word count under the kanji word everywhere (hand table SPELL).
2. Split compounds: two or three neighbouring kana tokens, written together, whose joined kana is the reading of a
   word of two or more kanji (written in kanji in >= 2 groups) become that word, with >= 2 votes.
3. Homophones: a token takes another word with the same reading (or read as the token is written) that fits its kana,
   with >= 2 votes, more than the token's own word, and no tie. (new, 12-26) Also a word one of whose inflected forms is
   written like the token (つかっ is 使う as well as 浸かる, かて 勝つ as well as 糅る): the dictionary of the kana tagger lists
   them. Names the games write in katakana (inputs/ja_katakana_names.tsv, speakers, and joinnames.py) are left alone. Auxiliaries and particles (UniDic 助動詞, 助詞) are
   left alone (added 12-26 after the check: the negative ない of 見ない had been relabelled 無い, 10,968 times). Not candidates: the same kanji with other okurigana,
   and words sharing main translations in two languages; near-synonyms tied with each other: the one written in kanji
   in more groups.
4. The same sentence elsewhere: an untouched token (or run of two or three) with the same kana and the same written
   words three on each side as a decided one takes the same decision; contexts decided two ways are skipped.
Output build/kana/kana_map.pkl.gz: {uid: [(position, from, to or None, how, sources)]}; sources is the list of
evidence that voted (ja, en, fr, de, ko, zh; 'hand' for pass 1; pass 4 gives 'same sentence' and the evidence
of the decision it copies)."""
import os, gzip, pickle, collections, re, time, unicodedata
import numpy as np
import fugashi, hanja
from opencc import OpenCC
import config as C
from func_words import FUNC
t00 = time.time()
LS = ('en', 'fr', 'de', 'ko')
KAN = re.compile(r'[\u4e00-\u9fff々]')
SPELL = {'キバ': '牙', 'ミツ': '蜜', 'リツ': '率', 'ぶつり': '物理', 'ナツ': '夏', 'ミキ': '幹', 'オノ': '斧', 'カコ': '過去',
         'カノウ': '可能', 'ヒカル': '光る', 'ゼンシン': '全身', 'フブキ': '吹雪', 'メス': '雌'}
SURF_SPELL = {('バイ', 'ばい'): '倍'}
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
GROUP = {u: g for u, (g, first) in pickle.load(gzip.open(C.p('reprints', 'groups.pkl.gz'))).items()}
def load_game(g):
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    JS = {u: v[1] for u, v in pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz'))).items()}
    ja = {u: r['ja'] for u, r in tok.items() if r.get('ja') and C.ja_usable(LG.get(u), JS.get(u, ''))}
    tgt = {'ko': {u: [x[1] for x in r['ko']] for u, r in tok.items() if r.get('ko')}}
    for L in ('en', 'fr', 'de'):
        fm = pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz')))
        tgt[L] = {u: v[0] for u, v in fm.items()}
    return ja, tgt
ALIGN = {L: pickle.load(gzip.open(C.p('align', f'ja-{L}.pkl.gz'))) for L in LS}
print('alignments loaded', round(time.time() - t00), flush=True)
# ---- pass 1: where each word is written in kanji, its translations there and its neighbours
JID, TID = {}, {L: {} for L in LS}
def jid(w): return JID.setdefault(w, len(JID))
ku_rows, kp_rows, nb_rows = [], {L: [] for L in LS}, []
# (new, 12-27) Words the games write in kana even where they use kanji (いつ, くれる, これ, どれ: 何時, 呉れる, 此れ, 何れ) had no evidence of
# their own, and lost to any word with two votes (いつ counted under 一 1,199 times). Theirs is taken from those lines.
oku_rows, okp_rows, onb_rows = [], {L: [] for L in LS}, []
# packed keys: word << 40 | other << 21 | group (groups < 2**21, other words < 2**19)
def pk3(a, b, c): return (a << 40) | (b << 21) | c
lines_with = collections.Counter(); n_lines = 0
for g in games:
    ja, tgt = load_game(g)
    a_ku, a_kp, a_nb = [], {L: [] for L in LS}, []
    b_ku, b_kp, b_nb = [], {L: [] for L in LS}, []
    for u, toks in ja.items():
        unit = GROUP[u]
        seq = [x[1] for x in toks]; ids = [jid(w) for w in seq]
        n_lines += 1; lines_with.update(set(ids))
        kan = [i for i, x in enumerate(toks) if KAN.search(x[0])]
        if not kan: continue
        ks2 = {i for i, x in enumerate(toks) if x[0] and not KAN.search(x[0]) and x[2] not in ('助動詞', '助詞', '接頭辞') and '〈' not in x[1]}
        for i in ks2:
            b_ku.append(pk3(ids[i], 0, unit))
            for x in ids[max(0, i - 2):i] + ids[i + 1:i + 3]:
                if x != ids[i]: b_nb.append(pk3(ids[i], x, unit))
        for i in kan:
            a_ku.append(pk3(ids[i], 0, unit))
            for x in ids[max(0, i - 2):i] + ids[i + 1:i + 3]:
                if x != ids[i]: a_nb.append(pk3(ids[i], x, unit))
        ks = set(kan)
        for L in LS:
            lk = ALIGN[L].get(u)
            if lk is None or not len(lk): continue
            tg = tgt[L].get(u)
            if not tg: continue
            td = TID[L]
            for i, j in lk.tolist():
                if i in ks and j < len(tg): a_kp[L].append(pk3(ids[i], td.setdefault(tg[j], len(td)), unit))
                if i in ks2 and j < len(tg): b_kp[L].append(pk3(ids[i], td.setdefault(tg[j], len(td)), unit))
    ku_rows.append(np.array(a_ku, dtype=np.int64)); nb_rows.append(np.array(a_nb, dtype=np.int64))
    for L in LS: kp_rows[L].append(np.array(a_kp[L], dtype=np.int64))
    oku_rows.append(np.unique(np.array(b_ku, dtype=np.int64))); onb_rows.append(np.unique(np.array(b_nb, dtype=np.int64)))
    for L in LS: okp_rows[L].append(np.unique(np.array(b_kp[L], dtype=np.int64)))
    print('pass 1', g, len(ja), round(time.time() - t00), flush=True)
WORD = {i: w for w, i in JID.items()}; TWORD = {L: {i: w for w, i in TID[L].items()} for L in LS}
assert max(len(JID), max(len(TID[L]) for L in LS)) < 2 ** 19 and len(GROUP) < 2 ** 21
def uniq_count(rows):
    a = np.unique(np.concatenate(rows))          # distinct (word, other, group)
    k, cnt = np.unique(a >> 21, return_counts=True)   # groups per (word, other)
    return [(int(x >> 19), int(x & ((1 << 19) - 1))) for x in k], cnt.tolist()
k, cnt = uniq_count(ku_rows)
KU = {w: c for (w, _), c in zip(k, cnt)}   # word -> groups where it is written in kanji
prof = collections.defaultdict(lambda: {L: set() for L in LS})
for L in LS:
    k, cnt = uniq_count(kp_rows[L])
    for (w, t), c in zip(k, cnt):
        if c >= 2 and c >= 0.2 * KU[w] and TWORD[L][t] not in FUNC.get(L, ()): prof[w][L].add(TWORD[L][t])
COMMON = {i for i, n in lines_with.items() if n > 0.02 * n_lines} | {JID[w] for w in FUNC['ja'] if w in JID}
k, cnt = uniq_count(nb_rows)
nprof = collections.defaultdict(set)
for (w, x), c in zip(k, cnt):
    if c >= 2 and x not in COMMON: nprof[w].add(x)
# KANAWORD: found in kana in 50 groups of lines that have kanji, and five times as often as in kanji. A translation counts from one use in
# 25 on, so that いつか (someday) and いつでも (any time) count beside いつも (always).
k, cnt = uniq_count(oku_rows); OKU = {w: c for (w, _), c in zip(k, cnt)}
KANAWORD = {w for w, c in OKU.items() if c >= 50 and c >= 5 * KU.get(w, 0)}
oprof = collections.defaultdict(lambda: {L: set() for L in LS})
for L in LS:
    k, cnt = uniq_count(okp_rows[L])
    for (w, t), c in zip(k, cnt):
        if w in KANAWORD and c >= 2 and c >= 0.04 * OKU[w] and TWORD[L][t] not in FUNC.get(L, ()): oprof[w][L].add(TWORD[L][t])
k, cnt = uniq_count(onb_rows)
onprof = collections.defaultdict(set)
for (w, x), c in zip(k, cnt):
    if w in KANAWORD and c >= 2 and x not in COMMON: onprof[w].add(x)
print('written in kana', len(KANAWORD), ' '.join(WORD[w] for w in sorted(KANAWORD, key=lambda w: -OKU[w])[:400]), flush=True)
del ku_rows, kp_rows, nb_rows, oku_rows, okp_rows, onb_rows
print('profiles', len(prof), 'neighbour profiles', len(nprof), round(time.time() - t00), flush=True)
tg_ = fugashi.Tagger()
def reading(w):
    toks = list(tg_(w))
    return ''.join((getattr(t.feature, 'lForm', None) or t.surface) for t in toks) if toks else None
read, same = {}, collections.defaultdict(set)
for w, i in JID.items():
    if (len(w) < 2 and not KAN.search(w)) or w in FUNC['ja'] or '〈' in w: continue
    r = reading(w)
    if r and len(r) >= 2: read[i] = r; same[r].add(i)
def kata(x):
    return ''.join(chr(ord(c) + 96) if '\u3041' <= c <= '\u3096' else c for c in x)
VOICED = dict(zip('ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ', 'カキクケコサシスセソタチツテトハヒフヘホハヒフヘホ'))
def fits(surface, r):
    s = kata(surface)
    if s and r and s[0] != r[0] and VOICED.get(s[0]) == r[0]: s = r[0] + s[1:]
    return s == r or (len(r) >= 2 and s.startswith(r[:-1]) and len(s) <= len(r) + 2)
# (new, 12-26) every word a kana spelling can stand for, inflected forms too (kanatag/make_dict.py)
FORMS = collections.defaultdict(set)
with open(C.p('kanatag', 'dict.tsv'), encoding='utf-8') as fh:
    for l in fh:
        r = l.split('\t')
        if not KAN.search(r[0]) and KAN.search(r[4]) and KU.get(JID.get(r[4]), 0) >= 2: FORMS[r[0]].add(JID[r[4]])
import csv, joinnames
PLAIN = re.compile(r'^[\u30a1-\u30fa\u30fc]{2,}$')
GAMENAME = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_katakana_names.tsv'), encoding='utf-8'), delimiter='\t') if r['speaker'] == '1'}
GAMENAME |= {x for v in joinnames.NAMES.values() for x in v.get('ja', ()) if PLAIN.match(x)}
from ja_kata import NOT_NAMES
GAMENAME -= set(SPELL) | NOT_NAMES
t2s = OpenCC('t2s')
JP2S = dict(zip('気巣仮鉄竜歩沢浜黒図応戦単弾獣蔵拡関発売読楽薬様権鉱粋砕帯霊険験銭対斉剤済営栄労実処総臓脳悩絵縁継続緑縄鳴塩層歳児揺稲乗剣検伝転軽経圧囲壊拠挙価巻涙焼暁蛍覚観歓勧収従渋獲穫広両満闘亀県変芸亜悪圏渓隠穏曽姫郷聴徳髪抜仏辺弁舗黙訳瀬頼覧隣塁譲醸錠壌',
                '气巢假铁龙步泽滨黑图应战单弹兽藏扩关发卖读乐药样权矿粹碎带灵险验钱对齐剂济营荣劳实处总脏脑恼绘缘继续绿绳鸣盐层岁儿摇稻乘剑检传转轻经压围坏据举价卷泪烧晓萤觉观欢劝收从涩获获广两满斗龟县变艺亚恶圈溪隐稳曾姬乡听德发拔佛边辩铺默译濑赖览邻垒让酿锭壤'))
rk, byprefix = {}, collections.defaultdict(set)
for w, n in KU.items():
    s = WORD[w]
    if n >= 2 and len(KAN.findall(s)) >= 2:
        r = reading(s)
        if r and len(r) >= 3: rk[w] = r; byprefix[r[:2]].add(w)
# (new, 12-27) Corrections of this kind read on the second build and found wrong (check_kana.py): never made. (from, to)
BLOCK = {tuple(x.split('>')) for x in '''何時>一 何時>言う 何時>入る 呉れる>来る 呉れる>君 こう>好 渡す>私 付ける>着く 否>言う いー>行く 発条>羽根 因る>四 何れ>取る いや>言う 嫌>否 良い>言う 人>一
大>多い 然う然う>早々 入る>一 入れる>要る 此れ>来る 此れ>今 行く>要る 初め>始める 様>良く 様>要 界>皆 言う>一 達>館 達>立つ いえ>言う そう>双 そう>素 すっ>素 ばっ>婆 つく>対 体>大
大きい>多い 寂れる>錆びる 祠>誇る 颯爽>察する つい>着く ねえ>無い 役>訳 掻く>回 書く>各 無い>内 但し>正しい 但し>正す 分ける>沸く 彼れ>何 敵う>可能 消化>上下 深い>不覚 知れる>真 葬送>早々 行く>生きる
被る>頭 言う>要る 訪ねる>尋ねる 送る>遅れる 氷>凍る 妾>少年 居る>以内 御>面白い で>出掛ける か>火炎 変える>火炎 匹>引き換え た>宝探し おっ>御腹 ね>年中 御>後 利く>聞き 異常>以上 方>形 相>会う 曰く>言う 発射>発する 我が>沸く 貯え>蓄える 行く>一旦'''.split()}
def near(a, b):
    return sum(bool(prof[a][L] & prof[b][L]) for L in LS) >= 2 if (a in prof and b in prof) else False
print('readings', len(read), 'compound readings', len(rk), round(time.time() - t00), flush=True)
# ---- pass 2: decide, line by line
def decide_game(g, ja, tgt, M):
    out = {}
    zcache = {}
    for u, toks in ja.items():
        seq = [JID[x[1]] for x in toks]; sf = [x[0] for x in toks]
        text = unicodedata.normalize('NFKC', JT[u][0]) if u in JT else ''
        al = {L: collections.defaultdict(set) for L in LS}; linked = {L: collections.Counter() for L in LS}; lks = {}
        for L in LS:
            lk = ALIGN[L].get(u); tg = tgt[L].get(u)
            if lk is None or not tg: lks[L] = []; continue
            lks[L] = [(i, j) for i, j in lk.tolist() if j < len(tg)]
            for i, j in lks[L]: al[L][i].add(tg[j]); linked[L][j] += 1
        mt = M.get(u, {})
        def zh_has(k):
            s = WORD[k]
            if not KAN.search(s): return 0
            if 'z' not in zcache:
                zz = (mt.get('zh-Hans') or mt.get('zh-Hans-CN') or '') + ' ' + (mt.get('zh-Hant') or '')
                zcache['z'] = t2s.convert(zz) if zz.strip() else ''
            z = zcache['z']
            return int(bool(z.strip()) and ''.join(JP2S.get(c, c) for c in t2s.convert(s)) in z)
        def hanja_has(k):
            s = WORD[k]
            if len(s) < 2 or not all(KAN.match(c) for c in s): return False
            ko = mt.get('ko') or ''
            return bool(ko.strip()) and hanja.translate(s, 'substitution') in ko
        fcache = {}
        def free(L, idx):
            key = (L, tuple(idx))
            if key not in fcache:
                own = collections.Counter(j for i, j in lks[L] if i in idx)
                tg = tgt[L].get(u) or ()
                fcache[key] = {t for j, t in enumerate(tg) if linked[L][j] == own[j]}
            return fcache[key]
        def match(L, words, p):
            if words & p: return True
            if L == 'de':
                return any(t.startswith(x) or t.endswith(x) for t in words for x in p if len(x) >= 4 and len(t) > len(x))
            return False
        def ctx_vote(k, cur, idx):
            i0, i1 = min(idx), max(idx)
            around = {x for x in seq[max(0, i0 - 2):i0] + seq[i1 + 1:i1 + 3] if x not in COMMON}
            if cur is None: return bool(around & nprof[k])
            if k == cur: return bool(around & (nprof[k] | onprof.get(k, set())))
            return bool(around & nprof[k]) and not around & (nprof[cur] | onprof.get(cur, set()))
        def votes(k, idx, use_free, cur=None):
            v, how = 0, []
            if ctx_vote(k, cur, idx): v += 1; how.append('ja')
            pk = prof[k] if k in prof else {L: set() for L in LS}
            if k == cur and k in oprof: pk = {L: pk[L] | oprof[k][L] for L in LS}      # the tokenizer's own word
            for L in LS:
                a = set().union(*(al[L][i] for i in idx))
                if match(L, a, pk[L]) or (use_free and match(L, free(L, idx), pk[L])) or (L == 'ko' and hanja_has(k)):
                    v += 1; how.append(L)
            if zh_has(k): v += 1; how.append('zh')
            return v, how
        res = []; used = set()
        for i, (w, s) in enumerate(zip(seq, sf)):
            ws = WORD[w]
            if s and not KAN.search(s) and (ws in SPELL or (ws, s) in SURF_SPELL):
                k = SPELL.get(ws) or SURF_SPELL[(ws, s)]
                res.append((i, ws, k, 'spelling', ['hand'])); used.add(i)
        cand = []
        for n in (3, 2):
            for i in range(len(seq) - n + 1):
                idx = range(i, i + n)
                parts = [sf[j] or '' for j in idx]
                if any(not p or KAN.search(p) or j in used or '〈' in WORD[seq[j]] for p, j in zip(parts, idx)): continue
                joined = ''.join(parts)
                if joined not in text: continue
                sj = kata(joined)
                for k in byprefix.get(sj[:2], ()):
                    if k in seq[i:i + n] or sj != rk[k] or (WORD[seq[i]], WORD[k]) in BLOCK: continue
                    v, how = votes(k, list(idx), False)
                    if v >= 2: cand.append((v, n, i, k, how))
        for v, n, i, k, how in sorted(cand, key=lambda c: (-c[0], -c[1], c[2])):
            idx = range(i, i + n)
            if any(j in used for j in idx): continue
            used.update(idx)
            res.append((i, WORD[seq[i]], WORD[k], 'join', how))
            for j in idx[1:]: res.append((j, WORD[seq[j]], None, 'join', how))
        for i, (w, s) in enumerate(zip(seq, sf)):
            ws = WORD[w]
            if i in used or not s or KAN.search(s) or '〈' in ws or ws in FUNC['ja']: continue
            if toks[i][2] in ('助動詞', '助詞'): continue   # auxiliaries and particles are not misread words (見ない is not 無い)
            if s == ws and s in GAMENAME: continue
            pool = {k for k in (same[read[w]] if w in read else set()) | same.get(kata(s), set()) if fits(s, read[k])} | FORMS.get(s, set())
            cands = [k for k in pool if k != w and KU.get(k, 0) >= 2 and (ws, WORD[k]) not in BLOCK
                     and not (KAN.search(ws) and set(KAN.findall(WORD[k])) == set(KAN.findall(ws)))
                     and not near(w, k)]
            if not cands: continue
            uf = len(read.get(w) or kata(s)) >= 3
            own = votes(w, [i], uf, w)[0]
            sc = sorted(((*votes(k, [i], uf, w), k) for k in cands), key=lambda x: -x[0])
            top = [x for x in sc if x[0] == sc[0][0]]
            if len(top) > 1 and all(near(a[2], b[2]) for a in top for b in top if a is not b):
                top = [max(top, key=lambda x: KU.get(x[2], 0))]
            if sc[0][0] >= 2 and sc[0][0] > own and len(top) == 1:
                v, how, k = top[0]
                res.append((i, ws, WORD[k], 'homophone', how))
        if res: out[u] = res
    return out
kmap = {}
JT = {}
for g in games:
    ja, tgt = load_game(g)
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    M = {m[0]: m[4] for m in C.messages(g)}
    kmap.update(decide_game(g, ja, tgt, M))
    print('pass 2', g, len(kmap), round(time.time() - t00), flush=True)
# ---- pass 4: the same sentence elsewhere
def ctxkey(seq, sf, i0, i1):
    left, right = sf[max(0, i0 - 3):i0], sf[i1 + 1:i1 + 4]
    if sum(bool(x) for x in left + right) < 4: return None
    return (tuple(seq[i0:i1 + 1]), tuple(sf[i0:i1 + 1]), tuple(left), tuple(right))
dec, clash = {}, set()
for g in games:
    ja, _ = load_game(g)
    for u, toks in ja.items():
        ch = kmap.get(u)
        if not ch: continue
        seq = [x[1] for x in toks]; sf = [x[0] for x in toks]
        ch = sorted(ch); i = 0
        while i < len(ch):
            j = i
            while j + 1 < len(ch) and ch[j + 1][2] is None and ch[j + 1][0] == ch[j][0] + 1: j += 1
            if ch[i][3] != 'spelling':
                key = ctxkey(seq, sf, ch[i][0], ch[j][0])
                if key:
                    val = tuple((c[1], c[2], c[3]) for c in ch[i:j + 1])
                    if key in dec and dec[key][0] != val: clash.add(key)
                    dec.setdefault(key, (val, ch[i][4]))
            i = j + 1
prop = collections.Counter()
for g in games:
    ja, _ = load_game(g)
    for u, toks in ja.items():
        seq = [x[1] for x in toks]; sf = [x[0] for x in toks]
        taken = {c[0] for c in kmap.get(u, ())}
        for i in range(len(seq)):
            for n in (3, 2, 1):
                if i + n > len(seq) or any(j in taken for j in range(i, i + n)): continue
                key = ctxkey(seq, sf, i, i + n - 1)
                if not key or key not in dec or key in clash: continue
                val, src = dec[key]
                for j, (a, b, how) in enumerate(val):
                    kmap.setdefault(u, []).append((i + j, a, b, how, ['same sentence'] + list(src)))
                taken.update(range(i, i + n)); prop[val[0][2]] += 1
                break
print('same sentence elsewhere:', dict(prop), round(time.time() - t00), flush=True)
with gzip.open(C.p('kana', 'kana_map.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(kmap, fh, protocol=5)
# the evidence tables, for the check of the corrections (check_kana.py)
with gzip.open(C.p('kana', 'profiles.pkl.gz'), 'wb', compresslevel=3) as fh:
    pickle.dump({'prof': {WORD[w]: {L: sorted(v) for L, v in d.items()} for w, d in prof.items() if any(d.values())},
                 'groups_in_kanji': {WORD[w]: n for w, n in KU.items()},
                 'reading': {WORD[w]: r for w, r in read.items()}}, fh, protocol=5)
cnt = collections.Counter(); kinds = collections.defaultdict(set)
for u, ch in kmap.items():
    for i, a, b, how, src in ch:
        if b is None: continue
        cnt[how] += 1; kinds[how].add((a, b))
print({h: (cnt[h], len(kinds[h])) for h in cnt}, round(time.time() - t00), flush=True)
