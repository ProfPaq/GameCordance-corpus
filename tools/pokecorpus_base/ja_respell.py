"""Japanese respellings made by hand before the vote-based kana fix, copied verbatim from the type keyness work
(user, 12-18: "Count under the right word"; 12-19: "Yes please." to recounting the Japanese; 12-20: "Yes please." to
spelling はな hana as 花 or 鼻 from the translations). Each list keeps the name of the script it comes from
(branch type-keyness-builders, tools/type_keyness/, and the counting copy pc_clean they were applied to):
  kana_fix.py (12-18), kana_fix3.py (12-19), ja_fix2.py (12-18), hana_fix.py (12-20), kana_fix5.py (12-20).
apply() runs them on a line after freq.clean, in their original scopes:
  kana-only games, all text: KF1_SUB and KF1_NOU (kana_fix.py), JF2_YUKI (ja_fix2.py), KF3_SUB and KF3_RX (kana_fix3.py)
  every game, all text: JF2_SUB (ja_fix2.py; katakana stand-ins keep compounds whole, JF2_DISPLAY gives their spelling)
  every game but HOME and Bank, all text: はな hana (hana_fix.py)
  Pokédex entries and move descriptions of every game: KF5_SUB, KF5_CHECKED, KF5_DIRECT (kana_fix5.py)
  then, on lines where one of these was made: REPAIR (new, 12-26), the misfires inside longer words"""
import re

# kana_fix.py (12-18)
KF1_SUB=[('せいそく','生息'),('のうみそ','脳味噌'),('４つののう','４つの脳'),('4つののう','4つの脳'),('のうがおおきく','脳がおおきく'),
('はっしゃ','発射'),('ふんしゃ','噴射'),('スプーンをまげ','スプーンを曲げ'),('じりょく','磁力'),('しんりょく','深緑'),('かいそくの','快速の'),
('りんぷん','鱗粉'),('たいりん','大輪'),('みちかけ','満ち欠け'),('いっしみだれぬ','一糸乱れぬ'),('かいひりつ','回避率'),('れいき','冷気'),
('たいへいよう','太平洋'),('りゅうひょう','流氷'),('ひょうてんか','氷点下'),('しとう','死闘'),('しゃくねつ','灼熱'),('あしば','足場'),
('ふべんなたいけい','ふべんな体型'),('ほうし','胞子'),('たいない','体内'),('たいもう','体毛'),('へんけい','変形'),('おいかけまわ','追いかけ回'),
('しつど','湿度'),('へたにて','下手にて'),('へたになっ','下手になっ'),('はかば','墓場'),('あっしゅく','圧縮'),('えきじょう','液状'),
('ちゅうじつ','忠実'),('れんけつ','連結'),('ひばな','火花'),('たいけい','体型'),('でんちゅう','電柱'),('でんかせいひん','電化製品'),('ほうでん','放電'),('そうでん','送電'),('ていでん','停電'),('でんげき','電撃'),('がったい','合体'),('どくバリ','毒針'),('どくばり','毒針')]
KF1_NOU = (r'(?<=[の な\u3000])のう(?=[\u3000 ]*[がをは])', '脳')

# kana_fix3.py (12-19)
KF3_SUB = [
 ('せい深緑', '精神力'), ('せいしんりょく', '精神力'),
 ('ちょうのうりょく', '超能力'), ('のうりょく', '能力'),
 ('みつめ', '見つめ'), ('ぜつめつ', '絶滅'), ('べつめい', '別名'),
 ('こだい', '古代'), ('てんてき', '天敵'), ('>てき<', '>敵<'), ('ちじょう', '地上'), ('りかい', '理解'), ('とりポケモン', '鳥ポケモン'), ('ひょうがき', '氷河期'), ('ひょうざん', '氷山'),
 ('めいそう', '瞑想'),
 ('がんばん', '岩盤'), ('がんじょう', '頑丈'), ('がんせき', '岩石'),
 ('はなびら', '花びら'), ('はなばたけ', '花畑'), ('はなひらく', '花開く'),
 ('ひきはな', '引き離'), ('はなつ', '放つ'), ('はなさな', '離さな'), ('はなさず', '離さず'), ('はなれ', '離れ'),
]
KF3_RX = [
 (r'(?<=[\u3000 \n>n])てき(?=[をにのがはも])', '敵'),
 (r'(?<=[\u3000 \nにで])すむ', '住む'), (r'(?<=[\u3000 \nにで])すんで', '住んで'),
 (r'(?<![びとっ|:])はね(?=[\u3000 \n]*[をでのがにはも、。])', '羽'),
]

# ja_fix2.py (12-18)
JF2_SUB=[('太平洋','タイヘイヨウ'),('手裏剣','シュリケン'),('静電気','セイデンキ'),('冬虫夏草','トウチュウカソウ'),('脳みそ','脳味噌'),('スプーンをまげて','スプーンを曲げて'),('りんぷん','鱗粉'),('どくバリ','毒針')]
JF2_DISPLAY={'タイヘイヨウ':'太平洋','シュリケン':'手裏剣','セイデンキ':'静電気','トウチュウカソウ':'冬虫夏草'}
JF2_YUKI = (r'(?<![いきゆ])ゆき(?=[\u3000 のやがをにおぐ])', '雪')

# hana_fix.py (12-20)
S = r'(?:[\u3000 ]|\\[nrc]|<[A-Z_]+>)*'
NOUN = re.compile(r'(?<![でくずにぼとつめかイ])はな(?!やか|<TTE>)(?=[をがのにはもでやと、。！\u3000 \n<\\]|$)')
FL = re.compile(r'flower|bloom|blossom|petal|fleur|pétale|floraison|blüte|blume|blüh', re.I)
NO = re.compile(r'\bnose|snout|nostril|proboscis|trunk|museau|\bnez\b|narine|trompe|\bnase|nüster|rüssel|schnauze', re.I)
SM = re.compile(r'smell|sniff|odorat|flair|geruch|riech|schnüffel', re.I)
JFL = re.compile('|'.join([
    r'はなが?' + S + r'(?:さ[くきいか]|ひら|ちる|ち[っり]|ない)',
    r'はなの?' + S + r'(?:ミツ|みつ|かおり|らくえん|あぜみち|あまい|ない)',
    r'はなを?' + S + r'(?:さか|そだて)',
    r'(?:きれいな|うつくしい|かわいい|ごうかな|ちいさな|しろい|まっかな|ちいさい|おおきな|大輪の|いろんな|さきみだれる|さきほこる|グラシデアの|サイズの)' + S + r'はな',
    r'おはな', r'フラワー', r'はなが' + S + r'ちいさ', r'はなに' + S + r'いやされ']))
JNO = re.compile('|'.join([
    r'はなの?' + S + r'(?:あな|さきっぽ|うえ|たかさ|しるし)',
    r'はなを?' + S + r'(?:ひくひく|くすぐ)',
    r'はなが?' + S + r'(?:まが|たか)',
    r'(?:つきでた|ながい)' + S + r'はな']))
def decide(j, t):
    fl, no = bool(FL.search(t)), bool(NO.search(t))
    if fl != no: return ('花' if fl else '鼻'), 'translation'
    jf, jn = bool(JFL.search(j)), bool(JNO.search(j))
    if jf != jn: return ('花' if jf else '鼻'), 'japanese'
    if not fl and not no and SM.search(t): return '鼻', 'smell'
    return None, ('both' if fl else 'neither')

# kana_fix5.py (12-20): kana_fix.json (= KF1_SUB) and these
KF5_SUB = [tuple(x) for x in KF1_SUB] + [tuple(x) for x in [
    ['ぜったいれいど', '絶対零度'], ['およぎ', '泳ぎ'], ['ようぶん', '養分'], ['たいぼく', '大木'], ['ふっかつ', '復活'],
    ['みつりん', '密林'], ['とくしゅ', '特殊'], ['すあな', '巣穴'], ['ぶんぷ', '分布'], ['きょうふ', '恐怖'], ['でんき', '電気'],
    ['もうどく', '猛毒'], ['どくそ', '毒素'], ['どくえき', '毒液'], ['どくぶくろ', '毒袋'], ['どくびし', '毒菱'], ['どくかふん', '毒花粉'],
    ['どくせい', '毒性'], ['どくづき', '毒突き'], ['ひざし', '日差し']]]
KF5_CHECKED = [  # (pattern, kanji, translation words)
    (r'さかな', '魚', r'fish|poisson|fisch'),
    (r'(?<![しかはなまぐたいおうけこさにで])あわ(?![せてれずな])', '泡', r'bubbl|foam|froth|bulle|écume|mousse|blase|schaum'),
    (r'(?<![とゅょるひん])どく(?!とく|しん|りつ|しょ|せん)', '毒', r'poison|toxi|venom|venin|gift'),
    (r'がいとう', '街灯', r'streetl|street lamp|street-lamp|lampadaire|réverbère|laterne'),
    (r'(?:(?<=[\u3000 \n>])|^)す(?=[をにのでがは<])', '巣', r'\bnests?\b|\bnid|\bnest'),
    (r'(?<![ぁ-ゖ|])いわ(?=[\u3000 <をがのにではもや\\]|タイプ)', '岩', r'rock|boulder|stone|roche|rocher|pierre|caill|fels|stein|brocken|geröll'),
    (r'(?<![ぁ-ゖ|])はっぱ', '葉っぱ', r'lea[fv]|feuill|blatt|blätt|laub|foliage'),
    (r'(?<![ぁ-ゖ|])てき(?=[\u3000 <のをにがはもへと]|$)', '敵', r'foe|enem|target|opponent|ennemi|adversaire|cible|gegner|feind|ziel'),
]
KF5_DIRECT = [
    (r'(?<![おかこすぞ])そら(?=[をにのがでへはも\u3000 <]|たか|高|から|まで)', '空'),
    (r'(?<![いきゆ])ゆき(?=[\u3000 のやがをにおぐ<]|状)', '雪'),
    (r'(?<=[0-9０-９])かい', '回'),
    (r'(?<![ぁ-ゖ|])かせき', '化石'),
    (r'(?<![ぁ-ゖ|])ひのこ(?!う)', '火の粉'),
    (r'(?<![ぁ-ゖ|])とくぼう', '特防'), (r'(?<![ぁ-ゖ|])とくこう', '特攻'), (r'(?<![ぁ-ゖ|])とくせい', '特性'),
    (r'(?<![ぁ-ゖ|])くさ(?=タイプ)', '草'), (r'(?<![ぁ-ゖ|])あく(?=タイプ)', '悪'),
    (r'(ノーマル|エスパー|ゴースト|ドラゴン|フェアリー)(?=タイプ)', '\\1\u3000'),   # split like the kanji type names (炎 + タイプ)
    (r'(?<![ァ-ヺー])カラ(?![ァ-ヺー])', '殻'),    # katakana カラ is the shell; the tokenizer reads it as 空 (empty/sky)
    (r'(?<![ぁ-ゖ|])せっし(?![ゃゅょ])', '摂氏'), (r'オゾンそう', 'オゾン層'), (r'まるのみ', '丸呑み'),
    (r'(?<![ぁ-ゖ|])ばくふう', '爆風'), (r'(?<![ぁ-ゖ|])たいふう', '台風'),
    (r'(?<!\|)ねんまく', '粘膜'), (r'(?<!\|)ねんえき', '粘液'),
    (r'ねんりき', '念力'), (r'ねんぱ(?!い)', '念波'), (r'(?<![ぁ-ゖ|])しゅうねん', '執念'), (r'(?<![ぁ-ゖ|])おんねん', '怨念'),
    (r'(?<=[0-9０-９])ねん', '年'), (r'(?<=おく)ねん', '年'), (r'(?<=億)ねん', '年'), (r'(?<=まん)ねん', '年'), (r'(?<=万)ねん', '年'),
    (r'(?<=せん)ねん', '年'), (r'(?<=千)ねん', '年'), (r'(?<=ひゃく)ねん', '年'), (r'(?<=百)ねん', '年'), (r'(?<=なん)ねん', '年'),
    (r'(?:(?<=[\u3000 \n>をにがはのへとも])|^)しんか(?![いんぜく])', '進化'),
]

# (new, 12-26) The substitutions above replace a stretch of kana wherever it stands, also inside a longer word. The
# check of 12-26 found these misfires in PokéCorpus; each is put right after the respellings, on lines where a
# respelling was made. kana_fix3.py already repaired the first one in the kana-only games, but kana_fix5.py made it
# again in the Pokédex entries and move descriptions of the other games.
REPAIR = [
    ('せい深緑', '精神力'),            # せいしんりょく seishinryoku, mental strength (Calm Mind, Meditite)
    ('えん深緑', '遠心力'),            # えんしんりょく enshinryoku, centrifugal force
    ('すい深緑', '推進力'),            # すいしんりょく suishinryoku, propulsion
    ('せい電気', '静電気'),            # せいでんき seidenki, static electricity
    ('でん磁力', '電磁力'),            # でんじりょく denjiryoku, electromagnetic force
    ('えい養分', '栄養分'),            # えいようぶん eiyōbun, nutrients
    ('こ鳥ポケモン', '小鳥ポケモン'),    # ことりポケモン kotori, Tiny Bird Pokémon
    ('ハエ鳥ポケモン', 'ハエとりポケモン'),  # hae-tori, fly-catching: not 鳥 tori, bird
    ('むし鳥ポケモン', 'むしとりポケモン'),  # mushi-tori, bug-catching
    ('かい胞子', 'かいほうし'),          # かいほうして kaihō shite, releasing / opening: not 胞子 hōshi, spores
    ('りょう理解', 'りょうりかい'),       # りょうり かいすう ryōri kaisū, Poffin sessions: not 理解 rikai
    ('おわ理解', 'おわりかい'),          # おわりかい owari kai, "is that all?"
    ('あた理解', 'あたりかい'),          # たいあたり かいすう taiatari kaisū, times tackled
    ('すりば地上', 'すりばちじょう'),     # すりばちじょう suribachijō, bowl-shaped: not 地上 chijō
]


def _sub_kf(t, a, b):
    pat = ('(?<!もっ)' if a == 'たいない' else '') + re.escape(a) + '(?![ゃゅょぁぃぅぇぉ])'
    return re.subn(pat, b, t)


def apply(t, kana_game, all_games, hana, dexmove, tr):
    """t: a Japanese line after freq.clean. tr: the line's English, French and German joined by spaces.
    Returns (text, [(rule, count)])."""
    log = []
    def note(rule, k):
        if k: log.append((rule, k))
    if kana_game:
        for a, b in KF1_SUB:
            t, k = _sub_kf(t, a, b); note('kana_fix:' + a, k)
        t, k = re.subn(KF1_NOU[0], KF1_NOU[1], t); note('kana_fix:のう', k)
    if all_games:
        for a, b in JF2_SUB:
            k = t.count(a)
            if k: t = t.replace(a, b); note('ja_fix2:' + a, k)
    if kana_game:
        t, k = re.subn(JF2_YUKI[0], JF2_YUKI[1], t); note('ja_fix2:ゆき', k)
        for a, b in KF3_SUB:
            k = t.count(a)
            if k: t = t.replace(a, b); note('kana_fix3:' + a, k)
        for pat, b in KF3_RX:
            t, k = re.subn(pat, b, t); note('kana_fix3:' + b, k)
    if hana and NOUN.search(t):
        h, why = decide(t, tr)
        if h:
            t, k = NOUN.subn(h, t); note('hana:' + h + ':' + why, k)
        else:
            note('hana:undecided:' + why, len(NOUN.findall(t)))
    if dexmove:
        for a, b in KF5_SUB:
            t, k = _sub_kf(t, a, b); note('kana_fix5:' + a, k)
        for pat, b, tw in KF5_CHECKED:
            if re.search(pat, t) and re.search(tw, tr, re.I):
                t, k = re.subn(pat, b, t); note('kana_fix5:' + b, k)
        for pat, b in KF5_DIRECT:
            t, k = re.subn(pat, b, t); note('kana_fix5:' + (b if '\\' not in b else 'split Xタイプ'), k)
    if any(r.startswith(('kana_fix', 'ja_fix2')) for r, k in log):
        for a, b in REPAIR:
            k = t.count(a)
            if k: t = t.replace(a, b); note('repair:' + a, k)
    return t, [x for x in log if not x[0].startswith('hana:undecided') or x[1]]
