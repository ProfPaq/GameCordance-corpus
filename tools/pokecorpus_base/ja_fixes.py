"""Final Japanese dictionary forms: kana_fix.py's corrections, then the later fixes of the type keyness work, in the
order rebuild5.py applies them (step 1.3–1.6 of drafts/proposed-method.md):
1. katakana stand-ins of ja_fix2.py back to their kanji (タイヘイヨウ -> 太平洋)
2. the kana map (kana_fix.py)
3. the two fixes from the check of 12-22 (kana_check13.py): 滴 (teki, drop) not relabelled 敵 (enemy); あつい relabelled
   暑い (hot weather) where the English line is about hot things (breath, flame, fire, lava, magma, a thing, a body,
   heat) and names no season, weather, climate, summer, place or area -> 熱い; (new, 12-26) also where it is about
   the heat of a fight (heart, soul, passion, blaze, spirit, get hot)
3b. (new, 12-26) the fixes from the check of 12-26 (check26 below): corrections put back, and corrections that join
   the word whole (し + 天王 -> 四天王, と + しょ + かん -> 図書館, ...)
4. the hand rules of kana_hand.py (12-22), on tokens the kana map left alone
5. dictionary-form corrections (rebuild5.py SURF_JA for every token; REMAP_JA and lemmatize_freq.MERGE_JA for tokens
   written in kana only, since a word the game writes in kanji is read from its kanji)
6. kanji compounds counted whole (compound_join.py, 12-22): two or three neighbouring tokens written all in kanji whose
   joined spelling is a JMdict headword
7. split readings counted under both words (both_map of compound_join.py, 12-22)
Output build/forms/ja/<Game>.pkl.gz: {uid: (forms, fixes, also)}: forms[i] = the form token i counts under ('' = counted
in the token before it); fixes {i: code}; also {i: second word} for split readings."""
import os, gzip, pickle, collections, re, csv
import config as C
import ja_respell as R
import ja_lemma_fixes as JL
from jamdict import Jamdict
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
KMAP = pickle.load(gzip.open(C.p('kana', 'kana_map.pkl.gz')))
KAN = re.compile(r'[\u4e00-\u9fff々]'); KANJI = re.compile(r'^[\u4e00-\u9fff々]+$')
PART = {'の', 'に', 'を', 'が', 'は', 'と', 'も', 'へ', 'より', 'から', 'で', 'や'}
jd = Jamdict()
JCACHE = C.p('kana', 'jmdict_cache.pkl')   # lookups kept between runs (JMdict does not change within a build)
jcache = pickle.load(open(JCACHE, 'rb')) if os.path.exists(JCACHE) else {}
def head(s):
    if s not in jcache: jcache[s] = bool(jd.lookup(s, strict_lookup=True).entries)
    return jcache[s]
DM = {}
for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t'):
    DM.setdefault((r['subject'], r['game']), []).append(r['message_id'])
BOTH = {('dex-0767', 'SunMoon', '後'): '跡', ('move-00008', 'LegendsZA', '凍る'): '氷',
        ('move-00058', 'LegendsZA', '凍る'): '氷', ('move-00059', 'LegendsZA', '凍る'): '氷'}
BOTH_MID = {}
for (sub, g, w), k in BOTH.items():
    for mid in DM.get((sub, g), ()): BOTH_MID[(mid, w)] = k
# (new, 12-26) What the check of the kana corrections that rest on no Korean or Chinese evidence found (step 1.3;
# check_kana.py lists them; every line of the 45 kinds with a reading shared by kanji of close meaning was read).
# Corrections put back to the tokenizer's word: (from, to) pairs that were wrong in every line read.
REVERT26 = {('分ける', '訳'), ('そう', '相'), ('付ける', '浸ける'), ('固い', '片'), ('止む', '山'), ('良い', '好く'),
            ('難い', '憎い'), ('負ける', '敗'), ('離す', '放す'), ('宛て', '当て')}
# Names the games write in katakana, put back wherever the kana fix relabelled them as words, also where Korean or
# Chinese agreed (Korean translates テンガン and トバリ as 천관 and 장막): Mt. Coronet, Veilstone, Unova, Lake Acuity,
# Rock Tunnel, the names Nozomi, Higashi and Miles.
NAMES26 = {'テンガン', 'トバリ', 'イッシュ', 'エイチ', 'イワヤマ', 'ノゾミ', 'ヒガシ', 'マイル'}
KATA = re.compile(r'^[\u30a1-\u30fa\u30fc]+$')
JISHIN_P = {'じぶん', 'わたし', 'わたくし', 'おまえ', 'おぬし', 'ぼく', 'スズナ'}
JISHIN_V = ('なく', 'ある', 'あっ', 'あり', 'ない', 'つ', 'もっ', 'もて', 'みなぎ')
def check26(km, sf, raw, forms, fixes, en):
    n = len(sf)
    def end(i):
        e = i
        while e + 1 in km and km[e + 1][1] is None: e += 1
        return e
    def put(j, w, code='check26'):
        forms[j] = w; fixes[j] = code
    for i in sorted(km):
        a, b, how, src = km[i]
        if not b: continue
        e = end(i); prv = sf[i - 1] if i else ''
        nxt = sf[e + 1] if e + 1 < n else ''; aft = sf[e + 2] if e + 2 < n else ''
        code = 'kana:' + how + '+check26'
        revert = ((a, b) in REVERT26 or sf[i] in NAMES26
                  or ((a, b) == ('振る', '降る') and KATA.match(sf[i]))                      # フラれる, dumped
                  or ((a, b) == ('アイ', '愛') and nxt == 'ラブ')                             # アイ ラブ, I love
                  or (b == '未定' and nxt == 'ない')                                         # みていない, not seen
                  or ((a, b) == ('拭く', '服') and sf[i].startswith('ふき'))                  # ふきたい, to wipe oneself dry
                  or ((a, b) == ('始め', '初め') and en == 'start')                          # 始め! Start!
                  or ((a, b) == ('始める', '初め') and (nxt == 'た' or (nxt == 'て' and aft == 'から')))   # began
                  or ((a, b) == ('自身', '自信') and prv in JISHIN_P                         # じぶんじしん, oneself
                      and (nxt in ('の', 'だ') or (nxt in ('を', 'が') and not aft.startswith(JISHIN_V))))
                  or ((a, b) == ('様', '用') and prv not in ('ご', 'ほう'))                   # ように, ような: 様 yō
                  or (b == '野山' and prv in ('とり', 'すな')))                             # ひのとりの やま, すなの やま
        if revert:
            for j in range(i, e + 1): put(j, raw[j], 'kana:reverted-check26')
            stats['check26 reverted'] += 1; continue
        if (a, b) == ('様', '用') and prv == 'ほう':                 # ほうようポケモン, Embrace Pokémon (Gardevoir)
            put(i - 1, '抱擁'); put(i, '', code)
        elif (a, b) == ('腹', 'ハラ'): put(i, '原', code)             # ホウエンのはら, Hoenn Field
        elif (a, b) == ('トオイ', '遠く'): put(i, '遠い', code)        # トオイ どこか, somewhere far
        elif (a, b) == ('吐く', '着く'): put(i, '突く', code)          # スキを つく, strike at an opening
        elif (a, b) == ('灯', '当'): put(i, '塔', code)               # ラジオとう, Radio Tower
        elif (a, b) == ('シュウ', '周') and nxt.startswith('りょう'):   # しゅうりょう, 終了 end
            put(i, '終了', code); put(e + 1, '')
        elif b == '間隔' and re.search(r'\bsense\b', en): put(i, '感覚', code)   # じかんの かんかく, sense of time
        elif b == '変える' and re.search(r'\b(leave|home)\b|\bgo back\b|\bcome back\b', en):
            put(i, '返る', code)                                     # かえっちゃう, leaving: 帰る, UniDic's 返る
        elif (a, b) == ('二十', '初') and nxt == 'ばい':              # はつばい, 発売 on sale
            put(i, '発売', code); put(e + 1, '')
        elif (a, b) == ('仕様', '書') and prv == 'ば':                # ばしょ, 場所 place
            put(i - 1, '場所'); put(i, '', code)
        elif (a, b) == ('石', '意思') and prv == 'けつ':              # けついし, 決意し resolve to
            put(i - 1, '決意'); put(i, 'する', code)
        elif (a, b) == ('版', '番') and prv == 'ひと':                # ひとばん, 一晩 one night
            put(i - 1, '一晩'); put(i, '', code)
        elif (a, b) == ('代理', '大理') and nxt == 'せき':            # だいりせき, 大理石 marble
            put(i, '大理石', code); put(e + 1, '')
        elif (a, b) == ('喫する', '喫茶') and nxt == 'てん':          # きっさてん, 喫茶店 cafe
            put(i, '喫茶店', code); put(e + 1, '')
        elif b == '天王' and prv == 'し':                            # してんのう, 四天王 the Elite Four
            put(i - 1, '四天王'); put(i, '', code)
        elif b == '回線' and re.search(r'\bround\b', en):            # かいせん, 回戦 round (Battle Dome)
            put(i, '回戦', code)
        elif b == '砂地' and nxt == 'ごく' and sf[e] == 'じ':          # すなじごく, 砂 + 地獄 (Sand Tomb)
            put(i, '砂', code); put(e, '地獄', code); put(e + 1, '')
        elif b == '図書' and (nxt == 'かん' or (nxt == 'か' and aft.startswith('ん'))):   # としょかん, 図書館 library
            put(i, '図書館', code); put(e + 1, '')
        elif b == '新生' and re.search(r'\bstar\b', en):             # しんせい あらわる, 新星 a new star
            put(i, '新星', code)
        else: continue
        stats['check26 changed'] += 1
stats = collections.Counter()
for g in games:
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    msgs = {m[0]: (m[1], m[4]) for m in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz')))}
    EN = pickle.load(gzip.open(C.p('forms', 'en', f'{g}.pkl.gz')))
    out = {}
    for u, rec in tok.items():
        toks = rec.get('ja')
        if not toks: continue
        mid, t = msgs[u]
        sf = [x[0] for x in toks]; raw = [x[1] for x in toks]
        forms = list(raw); fixes = {}; also = {}
        for i, w in enumerate(raw):
            if w in R.JF2_DISPLAY: forms[i] = R.JF2_DISPLAY[w]; fixes[i] = 'ja_fix2'
        en = ' '.join(EN[u][0]) if u in EN else ''
        taken = set(); km = {}
        for i, a, b, how, src in sorted(KMAP.get(u, ()), key=lambda c: c[0]):
            if b == '敵' and a == '滴': fixes[i] = 'kana:reverted'; taken.add(i); stats['check13 滴'] += 1; continue
            # (new, 12-26) heart, soul, passion, blaze, spirit, get hot: the hot of a fight, not of the weather
            if b == '暑い' and not re.search(r'season|weather|climate|summer|place|area|become hot', en) \
                    and re.search(r'breath|flame|fire|lava|magma|thing|body|heat|heart|soul|passion|blaze|spirit|get hot', en):
                b = '熱い'; how += '+check13'; stats['check13 熱い'] += 1
            how = how + ('[' + ','.join(src) + ']' if src else '')
            forms[i] = b or ''; fixes[i] = 'kana:' + how; taken.add(i); km[i] = (a, b, how, src)
        check26(km, sf, raw, forms, fixes, en)
        taken |= {j for j, c in fixes.items() if 'check26' in c}
        text = JT[u][0] if u in JT else ''
        add = []
        for i, (w, s) in enumerate(zip(raw, sf)):
            if i in taken or not s or KAN.search(s): continue
            nxt = raw[i + 1] if i + 1 < len(raw) else None; ns = sf[i + 1] if i + 1 < len(raw) else ''
            if w == '厠' and s == 'かわや': add.append([i, w, '川'])
            elif w == '堪る' and s[:3] in ('たまり', 'たまる', 'たまっ', 'たまれ'): add.append([i, w, '溜まる'])
            elif w == '竜' and s == 'りゅう' and re.search(r'current|stream|flow|rapid|torrent|updraft|draft|tide|whirlpool', en, re.I):
                add.append([i, w, '流'])
            elif w == '糞' and s == 'ふん' and ns == 'か' and i + 1 not in taken:
                add += [[i, w, '噴火'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif w == '放る' and s[:2] in ('ほっ', 'ほり', 'ほる', 'ほら', 'ほれ'): add.append([i, w, '掘る'])
            elif w == '方' and s == 'かた' and ns == 'な' and i + 1 not in taken:
                add += [[i, w, '刀'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif w == '方' and s == 'ほう' and ns.startswith('しゃせん') and i + 1 not in taken:
                add += [[i, w, '放射線'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif nxt == '弦' and ns == 'げん' and s == 'そう' and i + 1 not in taken:
                add += [[i, w, '草原'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif w == '買う' and s == 'かい' and ns == 'そう' and i + 1 not in taken:
                add += [[i, w, '海藻'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif nxt == '買う' and ns == 'かい' and s == 'は' and 'はかい' in text and i + 1 not in taken:
                add += [[i, w, '破壊'], [i + 1, nxt, None]]; taken.add(i + 1)
            elif w == '空く' and s == 'あい' and ns == 'て' and i + 1 not in taken:
                after = raw[i + 2] if i + 2 < len(raw) else None
                if after is None or after in PART:
                    add += [[i, w, '相手'], [i + 1, nxt, None]]; taken.add(i + 1)
            taken.add(i)
        for i, a, b in add:
            forms[i] = b or ''; fixes[i] = 'kana_hand'; stats['kana_hand'] += 1
        handed = {i for i, a, b in add}
        done = {i for i in fixes if fixes[i] != 'ja_fix2'}
        tr = ' '.join(t.get(l, '') for l in ('en', 'fr', 'de'))
        for i, (w, s) in enumerate(zip(raw, sf)):
            if i in done: continue
            kana = not KAN.search(s)
            if w in JL.SURF_JA:
                nw = JL.SURF_JA[w](s, tr)
                if nw != w: forms[i] = nw; fixes[i] = 'surf_ja'; stats['surf_ja'] += 1; continue
            if not kana: continue
            if w in JL.MERGE_JA: forms[i] = JL.MERGE_JA[w]; fixes[i] = 'merge_ja'; stats['merge_ja'] += 1; continue
            if w in JL.REMAP_JA and re.search(JL.REMAP_JA[w][1], tr, re.I):
                forms[i] = JL.REMAP_JA[w][0]; fixes[i] = 'remap_ja'; stats['remap_ja'] += 1
        busy = set(fixes) - {i for i in fixes if fixes[i] in ('surf_ja',)}
        i = 0
        while i < len(raw):
            hit = False
            for L in (3, 2):
                idx = range(i, i + L)
                if i + L > len(raw) or any(j in busy or not KANJI.match(sf[j] or '') or '〈' in raw[j] for j in idx): continue
                s = ''.join(sf[j] for j in idx)
                if head(s):
                    forms[i] = s; fixes[i] = 'compound'
                    for j in idx[1:]: forms[j] = ''; fixes[j] = 'compound'
                    stats['compound'] += 1; i += L; hit = True; break
            if not hit: i += 1
        for i, w in enumerate(raw):
            k = BOTH_MID.get((mid, forms[i]))
            if k and sf[i] in ('あと', 'こおり'): also[i] = k; stats['both'] += 1
        out[u] = (forms, fixes, also)
    with gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
    print(g, len(out), flush=True)
pickle.dump(jcache, open(JCACHE, 'wb'))
print(dict(stats))
