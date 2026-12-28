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
   joined spelling is a JMdict headword. (new, 12-26) The same compound written in kana (じてん + しゃ, 自転車), so that both spellings
   count as one word: neighbouring tokens written in kana whose dictionary forms are all kanji, when the joined forms are a
   JMdict headword, the joined kana is one of its readings, and the lines with kanji write it all in kanji more often than
   half in kana (私たち, お金, ギンガ団 stay two words there, so わたしたち, おかね, ギンガだん do here); where no line with kanji has it,
   it is joined unless a part is お/ご, たち, ら, さま or ども
6a. (new, 12-27) a word that the lines with kanji have whole and the kana tagger cuts in pieces (かんがえ + なおす, 考え直す; じつりょく + しゃ, 実力者):
   two to four neighbouring tokens written in kana, none of them a particle, an auxiliary or a verb like する, whose joined kana (five letters or
   more) is a spelling of that word, in any inflected form (kanatag/dict.tsv) or as a reading of the compound (JMdict)
6b. (new, 12-26) a word begun and broken off (カ…カセキ, ス…スタジアム, し、しんじられない): one or two letters that the next word
   begins with, standing alone before a pause, are no word of their own; they count as written, and one kana letter alone is not a word (load.py)
6c. (new, 12-26) the hand tables of the kana tagger (kanatag/tables): words it still cuts in two (cut_words.txt),
   homophones the English line tells apart (gloss_words.tsv), wrong readings brought back by a later step or by the
   fallback of the tokenizer (other_kata.txt); すき read 隙 (an opening) or 好き (like) by the words around it (opening)
6d. (new, 12-26) cries: where the English line is nothing but cries (sounds.py), a run of kana that would hold a word with kanji counts
   as written (ぶももっ, Bumomo!, has no 桃, peach, in it)
6f. (new, 12-27) words with kanji that UniDic takes for a name of that spelling (王子, prince, as オウジ; 花園, flower garden, as ハナゾノ; 真珠, pearl,
   as シンジュ) count as they are written
6g. (new, 12-27) words written in kana in a way no word list has, or in katakana where the base counts them in hiragana or kanji
   (inputs/word_forms_ja.tsv, made by word_forms/ja_kana.py): オヤブン under 親分, ジャマモノ under 邪魔者, ストーップ under ストップ; and one word
   spelled two ways in kanji (reason "spelling"): 子守唄 under 子守歌
6h. (new, 12-27) names in katakana that the tokenizer files under an ordinary word count as they are written (NAMEWORD)
6i. (new, 12-27) misreadings of kana found by reading every word with kanji that the text has only in kana and whose English line holds none of
   its dictionary meanings: rare words line by line (inputs/ja_misread.tsv, made by word_forms/ja_misread.py: わしの まごは, my grandson, had been
   read as 語派, a branch of languages), others by the word (inputs/ja_misread_words.tsv: こーゆー, such: 公有, publicly owned); then the rare
   kana words that no word list has and that are no row of known words (815, all read): words cut by a dash or a wavy line (クリスタルバ−ジョン,
   カムバ～ック), speech in katakana (ソダッタ), slang endings (ダッセー: ださい), pieces of words, the kana table read aloud;
   and the 445 rare kana words whose reading is a native word (ヒトツ: 一つ, スキ: 隙, オシリ: 尻)
6j. (new, 12-27) forms filed under the wrong word that also occur rightly read elsewhere, so that 6i could not see them (inputs/ja_written_as.tsv): のせいで,
   because of, stood under 生 (raw) and 星 (star), しょうがない under 性 (sex), シルバ (Silva) under シルバー (silver), 人型 (humanoid) under 人形 (doll),
   つまらない (boring) under 詰まる (to be stuffed). Found by comparing how each written form of a word is translated with how its other forms are, and by
   asking for each form in kana how often its English line holds one of the word's meanings; the forms below one in five were read (827)
6e. (new, 12-27) words in Latin letters count as one word whatever their case and width (Trade, TRADE); four or more of them in a row are a
   sentence in another language (the visitors of Black 2/White 2, the television programme that teaches English) and no Japanese words
7. split readings counted under both words (both_map of compound_join.py, 12-22)
Output build/forms/ja/<Game>.pkl.gz: {uid: (forms, fixes, also)}: forms[i] = the form token i counts under ('' = counted
in the token before it); fixes {i: code}; also {i: second word} for split readings."""
import os, gzip, pickle, collections, re, csv, sqlite3, unicodedata
import config as C
import ja_respell as R
import ja_lemma_fixes as JL
from jamdict import Jamdict
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
KMAP = pickle.load(gzip.open(C.p('kana', 'kana_map.pkl.gz')))
KAN = re.compile(r'[\u4e00-\u9fff々]'); KANJI = re.compile(r'^[\u4e00-\u9fff々]+$')
PART = {'の', 'に', 'を', 'が', 'は', 'と', 'も', 'へ', 'より', 'から', 'で', 'や'}
_sql = sqlite3.connect(Jamdict().db_file)         # JMdict: its headwords, and the readings of those with kanji
HEAD = {r[0] for r in _sql.execute('select text from Kanji')} | {r[0] for r in _sql.execute('select text from Kana')}
READ = collections.defaultdict(set)
def hira(x): return ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in x)
from kanatag.words import WRONG, LONGCUT, homophone, cutword
import notwords as NW
REPEATS = {}
VERBAL = ('ます', 'まし', 'ませ', 'ちゃ', 'てる', 'たい', 'たく', 'そう')      # いざないましょう, すいて きちゃった: verbs, not 誘い, 水滴
def opening(sf, i):
    """すき, スキ: 隙 (an opening) or 好き (like), by the words around it; None: no telling"""
    p1 = sf[i - 1] if i else ''; p2 = sf[i - 2] if i > 1 else ''; n1 = sf[i + 1] if i + 1 < len(sf) else ''; n2 = sf[i + 2] if i + 2 < len(sf) else ''
    if n1 == 'を' and n2[:1] in tuple('つ突ね狙み見与作窺うさ') and n2 or n1 == 'が' and (n2[:2] in ('でき', '出来', 'みあ', '見あ', '見当', 'うま', '生ま') or n2[:1] == 'な' and n2[:2] != 'なん') \
            or n1.startswith('だら') or n1 == 'など' or n1 == 'の' and n2[:1] in ('な', '無') and n2: return '隙'
    if n1 == 'に' and (p1 in ('その', 'ない', 'た', 'る', 'いる', 'てる', 'だ') or p1 == 'の' and p2 in ('るす', '留守')): return '隙'
    if p1 in ('だい', '大', 'が') and n1 not in ('を', 'に', 'が', 'の'): return '好き'
    return None
KANA1 = re.compile(r'^[\u3041-\u3096\u30a1-\u30fa][っッ]?$|^[\u3041-\u3096\u30a1-\u30fa][ゃゅょャュョーぁぃぅぇぉァィゥェォ][っッ]?$')
for w, y in _sql.execute('select k.text, n.text from Kanji k join Kana n on n.idseq = k.idseq'): READ[w].add(hira(y))
def head(s): return s in HEAD
def readings(s): return READ.get(s, ())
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
                  # (new, 12-27) from the check on the second build
                  or ((a, b) == ('機械', '機会') and re.search(r'\btrack', en))              # ついせきする きかい, a machine
                  or ((a, b) == ('長居', '長い') and nxt == 'を')                            # ながいを する, to stay too long
                  or ((a, b) == ('付く', '着く') and re.search(r'\bbutton', en))             # ボタンが ついている, it has buttons
                  or ((a, b) == ('攻める', '責める') and prv == 'じわじわ')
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
from func_words import FUNC
COMMON_JA = set(FUNC['ja'])
# how the lines with kanji write a compound: all in kanji (joined by the rule of 12-22) or half in kana (not joined)
WHOLE, HALF = collections.Counter(), collections.Counter()
SOLO, SPELLED = collections.Counter(), collections.defaultdict(collections.Counter)      # words with kanji the tokenizer has whole; the compounds as written
KANA_PARTS = {'御', '達', '等', '様', '共'}
for g in games:
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    for u, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
        toks = rec.get('ja') or ()
        if not any(KAN.search(x[0]) for x in toks): continue
        for x in toks:
            if KAN.search(x[0]) and '〈' not in x[1]: SOLO[x[1]] += 1
        text = JT[u][0] if u in JT else ''; full = [bool(KANJI.match(x[0])) for x in toks]; lk = [bool(KANJI.match(x[1])) for x in toks]
        for i in range(len(toks) - 1):
            for L in (3, 2):
                idx = range(i, i + L)
                if i + L > len(toks) or not any(full[j] for j in idx) or not all(lk[j] for j in idx): continue
                w = ''.join(toks[j][1] for j in idx); sj = ''.join(toks[j][0] for j in idx)
                if sj not in text: continue
                if all(full[j] for j in idx):
                    if head(sj): WHOLE[w] += 1; SPELLED[w][sj] += 1
                elif head(w): HALF[w] += 1
def kana_compound(w, parts):
    if WHOLE[w] or HALF[w]: return WHOLE[w] >= HALF[w]
    return not KANA_PARTS & set(parts)
# the kana spellings (five letters or more) of the words the lines with kanji have whole, in every inflected form (the tagger's
# dictionary), and of the compounds joined there (JMdict's readings): {kana: the word}, where one word clearly leads
_whole = collections.defaultdict(collections.Counter)
for l in open(C.p('kanatag', 'dict.tsv'), encoding='utf-8'):
    s_, _, _, _, w_ = l.split('\t', 5)[:5]
    if len(s_) >= 5 and SOLO[w_] and KAN.search(w_) and not KAN.search(s_): _whole[hira(s_)][w_] = SOLO[w_]
for w_, n_ in WHOLE.items():
    if n_ >= HALF[w_]:
        sj = SPELLED[w_].most_common(1)[0][0]
        for y in readings(sj):
            if len(y) >= 5: _whole[y][sj] += n_
INPIECES = {}
for y, c in _whole.items():
    (w_, n_), *rest = c.most_common(2)
    if not rest or n_ >= 3 * rest[0][1]: INPIECES[y] = w_
del _whole
NOTWHOLE = {'しょうぶごと'}              # しょうぶごとに: 勝負 and 毎, after each battle, not 勝負事
import fugashi
_tg = fugashi.Tagger(); _rk = {}
def R_KANA(s, w, tok):
    """the word in kana as it begins (化石: カセキ)"""
    if not KAN.search(s): return s
    if s not in _rk: _rk[s] = ''.join((getattr(t.feature, 'kana', None) or t.surface) for t in _tg(s))
    return _rk[s]
# cries (sounds.py en: spelled like one, or in no word list and only cried out; not the ordinary interjections)
CRY = {r['word'] for r in csv.DictReader(open(C.p('manifest', 'sounds_en.tsv'), encoding='utf-8'), delimiter='\t') if r['why'] != 'list'}
INRUN = re.compile(r'[ーっッ～〜]*')
def cry_runs(sf, raw, text):
    """the runs of a line that pauses, spaces and marks leave: (first token, last token, text), names left out"""
    out, p, cur = [], 0, None
    for i, s in enumerate(sf):
        a = text.find(s, p) if s else -1
        if a < 0: return []
        if cur and INRUN.fullmatch(text[p:a]): cur[1] = i; cur[3] = a + len(s)
        else:
            if cur: out.append(cur)
            cur = [i, i, a, a + len(s)]
        p = a + len(s)
    if cur: out.append(cur)
    return [(i, j, text[a:b + len(INRUN.match(text[b:]).group())]) for i, j, a, b in out if not any('〈' in raw[k] for k in range(i, j + 1))]
REALWORDS = set('けいじばん ありがとう それは ボクが みつけた おげんきー するにゃん やるにゃん しないにゃん あくしゆう あくむ くれつくる くろいきり なそのくさ ぬいくるみ ししょー しあわせー がんばろっと おいしいね おはよう こんばんは はじめまして おれもぬし アニキ マーくん ダグくん'.split())     # the English line is a cry, the Japanese is not
# (new, 12-27, evening) with the printed sounds of signs.py among the cries (Munch: むちゃ is no 無茶, reckless), the Japanese that is a word all the same
REALWORDS |= set('あいさつ あしがる うれしさ ちくしょう ささやき よなき てたたき はくしゅ くちぶえ よろしく たのもう たたく だれ みがく のみこむ すごい したたり おおきく はばたく つぶやく しずく いかづち はつでん きーる スクラッチする ブルブルふるえる たまたまだ うーみーっ うーみーッ'.split())
AS_WRITTEN = {'気高': '気高い', '燃': '燃え尽きる', '河原': '川原'}
WORDFORM, SPELLING = {}, {}
for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'word_forms_ja.tsv'), encoding='utf-8'), delimiter='\t'):
    (SPELLING if r['reason'] == 'spelling' else WORDFORM)[r['form']] = r['counts_as']
LATIN = re.compile(r'[A-Za-zＡ-Ｚａ-ｚÀ-ÿ]'); NOTLATIN = re.compile(r'[〈\u3041-\u30ff\u4e00-\u9fff]')
# (new, 12-27) step 6h: names of people, places and groups in katakana that the tokenizer (or 6g) files under an ordinary word: カツラ (Blaine)
# under 鬘 (wig), シオン (Lavender Town) under 子音 (consonant). They count as they are written (rulebook 5.9a: names are not merged). Found by
# comparing the games' own lists of names and the speakers' names with the English line. The English the line must hold; None: always.
MISREAD = {(r['written'], r['read_as'], r['before'], r['after']): '' if r['counts_as'] == '-' else r['counts_as']
           for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_misread.tsv'), encoding='utf-8'), delimiter='\t')}   # step 6i
MISREAD2 = {k[:2] for k in MISREAD}
MISWORD = {r['read_as']: (re.compile(r['before']), re.compile(r['after']), '' if r['counts_as'] == '-' else r['counts_as'])
           for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_misread_words.tsv'), encoding='utf-8'), delimiter='\t')}
# step 6j: a form as written and the word it was read as, by the words around it and the English line: {(written, read as): [(before, after,
# English, English must not match, counts as, tokens it takes in)]}, the first that fits
WRITTEN = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_written_as.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
    e = r['english']; neg = e.startswith('!')
    WRITTEN[(r['written'], r['read_as'])].append((re.compile(r['before']), re.compile(r['after']), re.compile(e[neg:], re.S) if e else None, neg,
                                                  '' if r['counts_as'] == '-' else r['counts_as'], int(r['joins'])))
import joinnames as _JN
IWA = next(_JN._canon('move', e, 'ja') for (k, e), v in _JN.NAMES.items() if k == 'move' and 'いわくだき' in v.get('ja', ()))      # Rock Smash
NAMEWORD = {k: re.compile(v, re.I) if v else None for k, v in (x.split('=') for x in """カツラ= ヤマブキ= シオン= キハダ= ギンガ= コンゴウ= グアイ= ミアレ= ノゾミ=nadia
ミキ=miki|\\bjo\\b|zoe|andrea テン=elan\\b タカ=\\bjon\\b|\\bdar\\b カコ=\\bkay\\b|lila シシ=deertrack ナツ=\\bkira\\b ウミ=\\beda\\b カイ=irida コブシ=magnus クロ=\\bbitt\\b ヒカリ=\\bdawn\\b ホシ=jael トリ=\\bjude\\b
イマ=\\brory\\b トシ=toshi ジン=\\bjed\\b ナベ=darryl バラ=bryony ツツジ=roxanne カスミ=misty ヤロー=milo フジ=pond トウトウ=caf[eé] ハナ=rosebud トコ=\\bkay\\b|\\btia\\b ヨロイ=\\bisle\\b
カンムリ=tundra|shrine|temple イチョウ=ginkgo|guild サビ=syndicate
ケジメ=maximo ハマナス= アオキ= ズイ=solaceon スグ=kiki グリ=grisham バンジロウ= ハップン=\\bpep\\b ムクロジ=soapberry ツバ=drayster シゲキ=morimoto
シルバ= オーバ=flint オリーヴ= バディ= シーツ= マー=\\bmo\\b|soffy|molayne|sophocles""".split())}
MASK = re.compile(r'\bmask', re.I)          # オモテ: 面, a mask (the Festival of Masks), not 表, the front
stats = collections.Counter(); READASNAME, ASWORD = collections.Counter(), collections.Counter()
for g in games:
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    msgs = {m[0]: (m[1], m[4]) for m in C.messages(g)}
    EN = pickle.load(gzip.open(C.p('forms', 'en', f'{g}.pkl.gz')))
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    out = {}
    for u, rec in tok.items():
        toks = rec.get('ja')
        if not toks: continue
        mid, t = msgs[u]
        sf = [x[0] for x in toks]; raw = [x[1] for x in toks]
        forms = list(raw); fixes = {}; also = {}
        for i, w in enumerate(raw):
            if w in R.JF2_DISPLAY: forms[i] = R.JF2_DISPLAY[w]; fixes[i] = 'ja_fix2'
        en = ' '.join(EN[u][0]) if u in EN else ''; entext = (t.get('en') or '').lower()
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
                if i + L > len(raw) or any('〈' in raw[j] for j in idx): continue
                if all(KANJI.match(sf[j] or '') and j not in busy for j in idx): s = ''.join(sf[j] for j in idx); ok = s in text and head(s) and s != '大大'      # 大大大発生, a massive mass outbreak: 大, 大, 大発生
                elif all(sf[j] and not KAN.search(sf[j]) and KANJI.match(forms[j] or '') and forms[j] not in COMMON_JA for j in idx):
                    s = ''.join(forms[j] for j in idx); k = ''.join(sf[j] for j in idx)
                    ok = k in text and hira(k) in readings(s) and kana_compound(s, [forms[j] for j in idx]) and not (s == '成る程' and i and sf[i - 1][-1:] in tuple('くに'))      # つよくなる ほど
                    stats['compound in kana'] += ok
                else: continue
                if ok:
                    forms[i] = s; fixes[i] = 'compound'
                    for j in idx[1:]: forms[j] = ''; fixes[j] = 'compound'
                    stats['compound'] += 1; i += L; hit = True; break
            if not hit: i += 1
        i = 0
        while i < len(raw):                                # a word the lines with kanji have whole, in pieces: 考える + 直す, 実力 + 射
            hit = 0
            for L in (4, 3, 2):
                idx = range(i, i + L)
                if i + L > len(raw) or any('〈' in raw[j] or not sf[j] or not forms[j] or KAN.search(sf[j]) or toks[j][2] in ('助詞', '助動詞')
                                           or raw[j] in COMMON_JA for j in idx): continue
                k = ''.join(sf[j] for j in idx); y = hira(k)
                if len(y) >= 5 and y in INPIECES and y not in NOTWHOLE and k in text:
                    forms[i] = INPIECES[y]; fixes[i] = 'in pieces'; hit = L; stats['in pieces'] += 1
                    for j in idx[1:]: forms[j] = ''; fixes[j] = 'in pieces'
                    break
            i += hit or 1
        for i, s in enumerate(sf[:-1]):
            if s and KANA1.match(s) and sf[i + 1] and '〈' not in raw[i] and forms[i] and toks[i][2] not in ('助詞', '助動詞') \
                    and hira(R_KANA(sf[i + 1], raw[i + 1], toks[i + 1])).startswith(hira(s.rstrip('っッー'))) and hira(sf[i + 1]) != hira(s):
                near_ = re.search(r'(?<![\w])' + re.escape(s) + r'(?:[\s…‥・.、,，―～〜！!？?-]+|ー+[\s…‥・.、,，]+)' + re.escape(sf[i + 1]), text)
                if near_: forms[i] = s; fixes[i] = 'broken off'; stats['broken off'] += 1
        for i, s in enumerate(sf):
            if not s or KAN.search(s) or not forms[i] or '〈' in forms[i]: continue
            k = ''; hit = None
            for j in range(i, min(i + 6, len(sf))):            # a word cut in two
                if not sf[j] or KAN.search(sf[j]) or '〈' in raw[j]: break
                k += sf[j]
                if len(k) > LONGCUT or k not in text: break
                w = cutword(k, entext)
                if w and not (j + 1 < len(sf) and sf[j + 1].startswith(VERBAL)): hit = (j, w)
            if hit and not (hit[0] == i and forms[i] == hit[1]):
                forms[i] = hit[1]; fixes[i] = 'cut word'; stats['cut word'] += 1
                for j in range(i + 1, hit[0] + 1): forms[j] = ''; fixes[j] = 'cut word'
                continue
            w = opening(sf, i) if s in ('すき', 'スキ') and forms[i] in ('隙', '好き') else homophone(s, forms[i], entext) or WRONG.get((s, forms[i]))
            if w == forms[i]: continue
            if w: forms[i] = w; fixes[i] = 'word table'; stats['word table'] += 1
        cry = [f for f in EN[u][0] if f] if u in EN else ()
        if cry and all(f in CRY for f in cry) and not any(KAN.search(s) for s in sf):        # ぶももっ / Bumomo!: no 桃 (peach) in it
            for i, j, r in cry_runs(sf, raw, text):
                if r in REALWORDS: continue
                if any(KAN.search(forms[k]) for k in range(i, j + 1)):
                    forms[i] = unicodedata.normalize('NFKC', r); fixes[i] = 'cry'; stats['cry'] += 1
                    for k in range(i + 1, j + 1): forms[k] = ''; fixes[k] = 'cry'
        for i, w in enumerate(forms):
            if not w or '〈' in w: continue
            m = MISREAD.get((sf[i], w, sf[i - 1] if i else '^', sf[i + 1] if i + 1 < len(sf) else '$')) if (sf[i], w) in MISREAD2 else None
            if m is not None: forms[i] = m; fixes[i] = 'misread'; stats['misread'] += 1; also.pop(i, None); continue
            pv = sf[i - 1] if i else ''; nx = sf[i + 1] if i + 1 < len(sf) else ''
            m = next((x for x in WRITTEN.get((sf[i], w), ()) if x[0].search(pv) and x[1].search(nx) and (x[2] is None or bool(x[2].search(entext)) != x[3])), None)
            if m is not None:
                forms[i] = m[4]; fixes[i] = 'misread'; stats['written as'] += 1; also.pop(i, None)
                for j in range(i + 1, min(i + 1 + m[5], len(forms))): forms[j] = ''; fixes[j] = 'misread'; also.pop(j, None)
                continue
            if w in MISWORD and not KAN.search(sf[i]):
                b, f, m = MISWORD[w]
                if b.search(sf[i - 1] if i else '') and f.search(sf[i + 1] if i + 1 < len(sf) else ''):
                    if w == '楮' and i + 1 < len(sf) and sf[i + 1] == 'びん': forms[i + 1] = ''; fixes[i + 1] = 'misread'
                    if m.startswith('〈'): m = IWA; forms[i + 1] = ''; fixes[i + 1] = 'misread'
                    forms[i], *more = m.split(' '); fixes[i] = 'misread'; stats['misread'] += 1; also.pop(i, None)
                    if more: also[i] = ' '.join(more)
                    continue
            if sf[i] in NAMEWORD and (NAMEWORD[sf[i]] is None or NAMEWORD[sf[i]].search(t.get('en') or '')):
                if w != sf[i]: forms[i] = sf[i]; fixes[i] = 'name as written'; stats['name as written'] += 1; also.pop(i, None)
                continue
            if w == '戦ぐ' and '戦' in sf[i]: w = forms[i] = '戦い'; fixes[i] = 'misread'        # 戦いで: in battle, not そよぐ (rustle)
            if w == '開会' and 'ー' in sf[i]: w = forms[i] = sf[i]; fixes[i] = 'cry'                # かーいかい, Machamp
            if sf[i] == 'オモテ' and w == '表' and MASK.search(t.get('en') or ''): w = forms[i] = '面'; fixes[i] = 'word form'
            if w in SPELLING and not (w == '吊る' and '吊' in sf[i]): w = forms[i] = SPELLING[w]; fixes[i] = 'spelling'; stats['spelling'] += 1
            if KAN.search(sf[i]):
                if KATA.match(w): forms[i] = AS_WRITTEN.get(sf[i], sf[i]); fixes[i] = 'as written'; stats['as written'] += 1; READASNAME[(forms[i], w)] += (LG.get(u) or ' ')[0] == 'ja'
                elif KANJI.match(sf[i]) and w == sf[i]: ASWORD[w] += 1
            elif w in WORDFORM and fixes.get(i) != 'broken off':
                forms[i], *more = WORDFORM[w].split(' '); fixes[i] = 'word form'; stats['word form'] += 1
                if more: also[i] = ' '.join(more)
        for i, w in enumerate(forms):                      # words in Latin letters: one word whatever the case (Trade, TRADE)
            if w and LATIN.search(w) and not NOTLATIN.search(w): forms[i] = unicodedata.normalize('NFKC', w).upper()
        la = [bool(LATIN.search(s or '')) and not NOTLATIN.search(s) and '〈' not in raw[i] for i, s in enumerate(sf)]; i = 0
        while i < len(la):
            j = i
            while j < len(la) and la[j]: j += 1
            if j - i >= 4:
                for k in range(i, j): forms[k] = ''; fixes[k] = 'other language'; stats['other language'] += 1
            i = j + 1
        for i, w in enumerate(raw):
            k = BOTH_MID.get((mid, forms[i]))
            if k and sf[i] in ('あと', 'こおり'): also[i] = k; stats['both'] += 1
        src = JT[u][1] if u in JT else ''
        for i, w in enumerate(forms):                      # (new, 12-28) 的 (mato, target) and 性 (saga, nature), not the endings -teki and -sei (content_readings.py)
            if w in ('的', '性') and i < len(toks) and str(toks[i][2]).startswith('名詞'): forms[i] = w + '/noun'; fixes[i] = 'noun'; stats['noun'] += 1
        rep = NW.apply('ja', C.restored(mid, 'ja', t.get(src) or t.get('ja') or t.get('ja-Hrkt') or ''), toks, forms, fixes, also)
        if rep: REPEATS[u] = rep
        out[u] = (forms, fixes, also)
    with gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
    print(g, len(out), flush=True)
print(dict(stats))
print('not words', dict(NW.stats)); pickle.dump(REPEATS, open(C.p('forms', 'ja', '_repeats.pkl'), 'wb'), protocol=5)
# words UniDic reads as a name more often than as the word: the general corpus has them under the name (steps35/runs.py)
with open(C.p('manifest', 'ja_read_as_names.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('word\tname\tuses_as_name\tuses_as_word\n')
    for (w, k), n in READASNAME.most_common():
        if n: fh.write(f'{w}\t{k}\t{n}\t{ASWORD[w]}\n')
