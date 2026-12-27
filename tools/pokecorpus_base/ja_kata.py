"""Japanese speech written in katakana, respelled in hiragana before the text is cut into words (new, 12-26; step 1.7 of
drafts/proposed-method.md, rulebook 5.9a: spelling variants count under the standard spelling).

Robots, ghosts, foreigners and film characters speak in katakana (我ニ 事ヲ 問ウ トハ 愚カナ, フットボールハ チテキナ スポーツ),
other speakers write single words that way (スベテ, ウレシイ, タイホ). The tokenizer reads such a stretch as one unknown word, so
each inflected form with its particles counted as a word of its own (ドウナルノ, ツラレテ, ゴウノ). respell(text) writes in
hiragana the katakana that reads as ordinary Japanese; the tokenizer then finds its words, and the kana fix treats them like
any other kana. Names, loanwords and sounds stay in katakana.

1. single(): one katakana letter among hiragana (うれしくテ, みんナが, きっト, だゼ) goes to hiragana; not コ after a word that
   describes it (このコ, 子). At the start of a word only in lines that also mix letters inside words (デてイケ, ドうゾ).
2. best(): for each run of katakana, the ways to read it: as written; in hiragana (the long mark kept, written out, or
   dropped at the end; a final small tsu or small vowel dropped); or a known katakana word with the rest in hiragana
   (フットボール|は, もうそう|トレイン). Kept is the reading for which the whole line is likeliest to the tokenizer's own
   model (lowest total cost of UniDic, MeCab). A reading must make sense: known words only, no noun, prefix or suffix of
   one letter (ラララ is not 等 + 等 + 等), no exclamation repeated.
   In a line where a run has been respelled, or without any hiragana, the other runs get a bonus (6,000 cost points).
   Not touched: official names, the katakana of the games' name lists and speaker labels (inputs/ja_katakana_names.tsv),
   loanwords (UniDic, JMdict, the general corpus), strings of these, and runs with a foreign syllable (ティ, ファ, ウォ).
Check: every kind of respelling made two times or more was read (1,300 kinds), and a sample of the rest."""
import csv, functools, os, re
import MeCab, unidic_lite, jaconv
from jamdict import Jamdict
import config as C
import joinnames as JN
import ja_respell as R
T = MeCab.Tagger(f'-d {unidic_lite.DICDIR} -r /dev/null')
RUN = re.compile(r'[\u30a1-\u30fa\u30fc]+')
KANJI = re.compile(r'[\u4e00-\u9fff々]')
HIRA = re.compile(r'[\u3041-\u3096]')
@functools.lru_cache(maxsize=4000)
def parse(x):
    """(total cost, [(surface, lemma, part of speech, origin, unknown?)])"""
    n = T.parseToNode(x); out = []; last = None
    while n:
        if n.surface:
            f = n.feature.split(',')
            out.append((n.surface, f[7] if len(f) > 7 else None, f[0], f[12] if len(f) > 12 else None, n.stat == 1))
        last = n; n = n.next
    return last.cost, tuple(out)
NAMES = {p for v in JN.NAMES.values() for s in v.get('ja', ()) for p in RUN.findall(s) if len(p) >= 2}
GC, GCALL = {}, {}
for _r in csv.DictReader(open(os.path.join(C.GC, 'general_corpus_ja.tsv'), encoding='utf-8'), delimiter='\t'):
    GCALL[_r['word']] = max(GCALL.get(_r['word'], 0), float(_r['rate_per_million'] or 0))
    if RUN.fullmatch(_r['word']): GC[_r['word']] = float(_r['rate_per_million'] or 0)
GAMENAMES, SPEAKERS = set(), set()
for _r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_katakana_names.tsv'), encoding='utf-8'), delimiter='\t'):
    GAMENAMES.add(_r['word'])
    if _r['speaker'] == '1': SPEAKERS.add(_r['word'])
# kept as written: the stand-ins of ja_respell.py (タイヘイヨウ for 太平洋), and names, nicknames, cries and refrains the
# lists do not hold (read in the list of respellings, manifest/ja_katakana.tsv)
MORE_NAMES = set(R.JF2_DISPLAY) | set("""ユリーカ シータ テーカ アマサダ サービスデー ホリダー ビレ シャバダバ オーカルチャー マイガッ ファイニー
クラークラー ジェンガラ シェルジ スイトナ スパーナ カリント クラウンバ カムンバ アイゴブリド シビルドンノナイト ゴルドン ナッシ シャワ ミルタ ノコロン ドード ベトベ
ヤミカ ゴスト ウツド ニョ オコ オムス バト ゴルルー ウルト イヤハァ グローバルミ グローバルミラク コンヌ キュッピ ゴイスー ウンバ キャシャン ブルゥ グア チャモ
ニラ ビレ""".split())
# ordinary words that stand in the lists (pronouns, phrases of the chat menus)
NOT_NAMES = set('ヘンシン エンリョ マタ カラ コレ ソレ オマエ ナイ ワタシ オレ ヨリ ミンナ ニンゲン マデ クダサイ トモダチ アナタ ホント ヤツ コト ゴメン イツカ アンタ モノ マダ キミ イチバン スルト シテイマス ヒト オメェ クン モン カベ ヨイ テル ナゾノ キノウ ナウイ マッスグ デスヨ コウゲキ ココハ ウソッ ウソ スキ ソウ カオ キレイ エイゴ グライ マブシイ オイラ ゼンコク トウキョー アリガトウゴザイマシタ ナイショ アタイ イロ モッテ ナァ ッス ナゴリ ヨル カラダ ソーサク タチ キサマ アニキ オヤジ ケンカ オカネ オマカセ スバヤサ ココロ ツツミコム オドル マエ シンキ ドコー ナゾー キマ オコリ ウツリ'.split())
FOREIGN = re.compile(r'[テデ][ィュ]|[フツ][ァィェォ]|ウ[ィェォ]|ヴ|[トド]ゥ|[シジチ]ェ|[ァィゥェォ][ァィゥェォ]?ン')
SMALL = {'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o'}
VOWEL_OF, LONG = {}, {}
for _row, _v, _l in (('あかさたなはまやらわがざだばぱぁゃ', 'a', 'あ'), ('いきしちにひみりぎじぢびぴぃ', 'i', 'い'),
                     ('うくすつぬふむゆるぐずづぶぷぅゅ', 'u', 'う'), ('えけせてねへめれげぜでべぺぇ', 'e', 'い'),
                     ('おこそとのほもよろをごぞどぼぽぉょ', 'o', 'う')):
    for _ch in _row: VOWEL_OF[_ch] = _v; LONG[_ch] = _l
@functools.lru_cache(maxsize=100000)
def isname(w): return (w in GAMENAMES and w not in NOT_NAMES) or w in MORE_NAMES
@functools.lru_cache(maxsize=100000)
def ordinary(w):
    """In hiragana, one common word of the general corpus (コレ, マタ, クダサイ)?"""
    t = parse(jaconv.kata2hira(w))[1]
    return bool(t) and not t[0][4] and len(t[0][0]) == len(w) and GCALL.get(t[0][1] or '', 0) >= 5
_jd = Jamdict()
@functools.lru_cache(maxsize=100000)
def known(w):
    """A word that is normally written in katakana: a name or a loanword."""
    if len(w) < 2: return False
    if isname(w) or w in NAMES or w in GC: return True
    t = parse(w)[1]
    if len(t) == 1 and not t[0][4] and t[0][3] in ('外', '固', '混'): return True
    return bool(_jd.lookup(w, strict_lookup=True).entries)
def solid(w):
    if len(w) >= 3: return known(w)
    return w in NAMES or (GC.get(w, 0) >= 3 and len(parse(w)[1]) == 1 and parse(w)[1][0][3] == '外')
@functools.lru_cache(maxsize=100000)
def compound(w):
    """A string of known words (ビッグカナリィ)?"""
    n = len(w); ok = [True] + [False] * n
    for j in range(2, n + 1): ok[j] = any(ok[i] and solid(w[i:j]) for i in range(0, j - 1))
    return n >= 4 and ok[n]
def core(w):
    """Without the marks that draw out or clip the end (グレイトッ, バシャーモー, グレイトォ)."""
    while len(w) > 1:
        h = jaconv.kata2hira(w[-2:])
        if w[-1] in 'ッー' or (h[1] in SMALL and VOWEL_OF.get(h[0]) == SMALL[h[1]]): w = w[:-1]
        else: break
    return w
REDUP = re.compile(r'^(.{1,3}?ッ?)\1+(?:\1|.)?[ッーァィゥェォ]*$')
PART = set('は が を に の で と も へ や か ね よ な だ です さ ぞ ぜ って から まで より だけ には では とは のは のに だよ だね だな かな なの なら でも にも にて として ですか でした だった だぜ だぞ なんて ばかり しか ほど など わ っす っすよ っすね なんです なのだ なのか ですね ですよ だろう だろ だわ かい かも'.split())
CONTENT = ('名詞', '動詞', '形容詞', '副詞', '形状詞', '代名詞', '連体詞', '感動詞', '接続詞')
def hira(w):
    h = jaconv.kata2hira(w); outs = [h]
    if 'ー' in h:
        def full(x):
            s = ''
            for ch in x: s += (LONG.get(s[-1], '') if s else '') if ch == 'ー' else ch
            return s
        d = re.sub(r'(?<=[まで])ー+(?=す)|(?<=せ)ー+(?=ん)|ー+(?=い$)', '', h).rstrip('ー')   # マース, デース, セーン, サーイ
        outs += [full(h), h.rstrip('ー'), full(h.rstrip('ー')), d, full(d)]
    for o in list(outs):
        q = o
        while q and (q[-1] == 'っ' or (len(q) > 1 and q[-1] in SMALL and VOWEL_OF.get(q[-2]) == SMALL[q[-1]])): q = q[:-1]
        if q and q != o: outs.append(q)
    return list(dict.fromkeys(o for o in outs if o))
def variants(w):
    if re.fullmatch(r'(?:[ァ-ヺ][ァィゥェォャュョ]?ー+ッ?)+', w) and len(w) <= 4: return []   # ミー, ピーッ
    pronoun = w[:2] in ('ユー', 'ミー')                                                       # you, me: ユーノ is ユーの
    out = [] if pronoun else hira(w)
    n = len(w)
    for i in range(2, n):
        if w[i] in 'ーッァィゥェォャュョン': continue
        if w[:i] == 'ナン': continue                                                      # 何, not the bread
        if (pronoun and i == 2) or (known(w[:i]) and (i >= 3 or w[:i] in NAMES or GC.get(w[:i], 0) >= 3 or ordinary(w[:i]))):
            out += [w[:i] + h for h in hira(w[i:]) if i >= 3 or h in PART]
        j = i - 1
        if n - j >= 3 and w[j] not in 'ーッァィゥェォャュョン' and known(w[j:]):
            for h in hira(w[:j]):
                t = parse(h)[1]
                if not (t and t[0][2] == '感動詞'): out.append(h + w[j:])
    return list(dict.fromkeys(out))
def sense(o, w):
    """Do the respelled letters read as words? (see 2. above)"""
    k = re.match(r'[\u30a1-\u30fa\u30fc]*', o).end(); h = o[k:]
    if not h or RUN.search(h): h = o
    t = parse(h)[1]
    if any(x[4] for x in t): return False
    if REDUP.match(w) and len(t) > 1: return False
    if len(t) == 1 or h in ('やだ', 'やだよ', 'いやだ'): return True
    if t[0][0] in ('お', 'ご') and t[0][2] == '接頭辞': t = t[1:]
    if any(len(x[0]) == 1 and x[2] in ('名詞', '接尾辞', '接頭辞', '記号', '感動詞', '副詞', '補助記号') for x in t): return False
    return k > 0 or any(len(x[0]) >= 2 and x[2] in CONTENT for x in t) or all(x[2] in ('助詞', '助動詞') for x in t)
def clean_parse(x, a, b):
    """No unknown word in the respelled stretch."""
    p = 0
    for s, l, pos, g, unk in parse(x)[1]:
        k = x.find(s, p); p = k + len(s)
        if p > a and k < b and unk: return False
    return True
ONE = re.compile(r'(?<=[\u3041-\u3096])(?<!っ)([\u30a1-\u30f4])(?![\u30a1-\u30fa\u30fc])')
ONE_S = re.compile(r'(?<![\u30a1-\u30fa\u30fc])([\u30a1-\u30f4])(?=[\u3041-\u3096])')
# words the tokenizer does not find in hiragana either, written in their kanji
HAND = {'シンカ': '進化', 'ハナイキ': '鼻息', 'マイラレタ': 'まいられた'}
HAND_RX = re.compile(r'(?<![\u30a1-\u30fa\u30fc])(?:' + '|'.join(HAND) + r')(?![\u30a1-\u30fa\u30fc])')
def single(text):
    def r(m):
        ch = m.group(1)
        return ch if ch == 'コ' and text[m.start() - 1] in 'のなるいたうくん' else jaconv.kata2hira(ch)
    y = ONE.sub(r, text)
    t = text.replace('っス', '').replace('んス', '')
    if re.search(r'[\u3041-\u3096][\u30a1-\u30b2\u30b4-\u30f4](?=[\u3041-\u3096])', t) and \
            len(re.findall(r'(?<![\u30a1-\u30fa\u30fc\u4e00-\u9fff])[\u30a1-\u30f4](?=[\u3041-\u3096])', text)) >= 2:
        y = ONE_S.sub(lambda m: jaconv.kata2hira(m.group(1)), y)
    return y
def best(text, bonus=6000, rounds=3):
    parts, runs, p = [], [], 0
    for m in RUN.finditer(text): parts.append(text[p:m.start()]); runs.append(m.group()); p = m.end()
    tail = text[p:]; cur = list(runs)
    if not runs or all(len(w) > 1 and known(w) for w in runs) and not any(q and KANJI.match(q[-1]) for q in parts): return text, ()
    def build(c): return ''.join(x + y for x, y in zip(parts, c)) + tail
    att = [bool(q) and bool(KANJI.match(q[-1])) for q in parts]   # written on to a kanji: an ending or a particle
    hs = len(HIRA.findall(text)); ks = sum(map(len, runs))
    for phase in (0, 1):
        if phase:
            doubt = [w for w in runs if len(w) > 1 and not known(w) and not compound(w)]
            allsense = hs == 0 and doubt and sum(map(len, doubt)) >= 6 and \
                all(not REDUP.match(w) and any(sense(o, w) for o in variants(w)) for w in doubt)
            if not (cur != runs or allsense) or hs > 0.3 * (hs + ks): break
        for _ in range(rounds):
            changed = False
            for i, w in enumerate(runs):
                # "known" from a menu or a dictionary entry alone is open to doubt in a line that is katakana throughout
                weak = phase and w not in NAMES and w not in SPEAKERS and w not in MORE_NAMES and \
                    ((len(w) <= 3 and not isname(w) and GC.get(w, 0) < 1) or ordinary(w))
                loan = bool(FOREIGN.search(w)) and not re.search(r'[テネメ]ェ', w)
                if len(w) == 1 and (not att[i] or w in 'ヶヵケコ'): opts = [w]
                elif att[i] and (phase or len(w) < 3 or not known(w) or ordinary(w)): opts = [w] + variants(w)
                elif (not known(w) or weak) and not compound(w) \
                        and not (core(w) != w and (known(core(w)) and not ordinary(core(w)) or compound(core(w)))) \
                        and not (loan and not any(known(w[:k]) for k in range(3, len(w)))):
                    opts = [w] + [o for o in variants(w) if len(o) > 1 and sense(o, w)]
                else: opts = [w]
                if len(opts) == 1: continue
                whole = any(not RUN.search(o) and len(parse(o)[1]) == 1 and not parse(o)[1][0][4] for o in opts[1:])   # モシヤ is もしや, not モシ + や
                sc = []
                for o in opts:
                    c = list(cur); c[i] = o; x = build(c); v = parse(x)[0]
                    if o != w and RUN.search(o) and whole: v += 6000
                    if phase and o != w:
                        a = sum(len(q) + len(r) for q, r in zip(parts[:i], c[:i])) + len(parts[i])
                        if clean_parse(x, a, a + len(o)): v -= bonus
                    sc.append((v, o))
                o = min(sc)[1]
                if o != cur[i]: cur[i] = o; changed = True
            if not changed: break
    return build(cur), tuple((a, b) for a, b in zip(runs, cur) if a != b)
@functools.lru_cache(maxsize=200000)
def respell(text):
    """(text, ((katakana, respelled), ...))"""
    y = single(text)
    done = [('single letter', '')] * sum(a != b for a, b in zip(text, y))
    done += [(m, HAND[m]) for m in HAND_RX.findall(y)]
    y = HAND_RX.sub(lambda m: HAND[m.group()], y)
    z, ch = best(y)
    return z, tuple(done) + ch
