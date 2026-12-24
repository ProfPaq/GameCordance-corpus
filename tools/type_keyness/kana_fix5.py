# Type lines, Japanese (12-20, rebuild 5): kana the tokenizer reads as the wrong word are spelled out before counting
# (user 12-18: "Count under the right word"). Applies to every game's type lines, since kanji games also write
# these words in kana. Unambiguous spellings are replaced directly; ambiguous ones only when the aligned
# English, French or German line names the meaning.
import re, glob, json, collections, shutil, os
SUB = json.load(open('/home/claude/types/kana_fix.json')) + [
    ['ぜったいれいど', '絶対零度'], ['およぎ', '泳ぎ'], ['ようぶん', '養分'], ['たいぼく', '大木'], ['ふっかつ', '復活'],
    ['みつりん', '密林'], ['とくしゅ', '特殊'], ['すあな', '巣穴'], ['ぶんぷ', '分布'], ['きょうふ', '恐怖'], ['でんき', '電気'],
    ['もうどく', '猛毒'], ['どくそ', '毒素'], ['どくえき', '毒液'], ['どくぶくろ', '毒袋'], ['どくびし', '毒菱'], ['どくかふん', '毒花粉'],
    ['どくせい', '毒性'], ['どくづき', '毒突き'], ['ひざし', '日差し']]
CHECKED = [  # (pattern, kanji, translation words)
    (r'さかな', '魚', r'fish|poisson|fisch'),
    (r'(?<![しかはなまぐたいおうけこさにで])あわ(?![せてれずな])', '泡', r'bubbl|foam|froth|bulle|écume|mousse|blase|schaum'),
    (r'(?<![とゅょるひん])どく(?!とく|しん|りつ|しょ|せん)', '毒', r'poison|toxi|venom|venin|gift'),
    (r'がいとう', '街灯', r'streetl|street lamp|street-lamp|lampadaire|réverbère|laterne'),
    (r'(?:(?<=[\u3000 \n>])|^)す(?=[をにのでがは<])', '巣', r'\bnests?\b|\bnid|\bnest'),
    (r'(?<![ぁ-ゖ|])いわ(?=[\u3000 <をがのにではもや\\]|タイプ)', '岩', r'rock|boulder|stone|roche|rocher|pierre|caill|fels|stein|brocken|geröll'),
    (r'(?<![ぁ-ゖ|])はっぱ', '葉っぱ', r'lea[fv]|feuill|blatt|blätt|laub|foliage'),
    (r'(?<![ぁ-ゖ|])てき(?=[\u3000 <のをにがはもへと]|$)', '敵', r'foe|enem|target|opponent|ennemi|adversaire|cible|gegner|feind|ziel'),
]
DIRECT = [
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
n = collections.Counter()
KANJI = json.load(open('/home/claude/types/align/kanji_for_kana.json'))
os.makedirs('/home/claude/bak/k5', exist_ok=True)
for d in sorted(glob.glob('/home/claude/types/corpus_types/*/')):
    T = d.rstrip('/').split('/')[-1]
    if not os.path.exists(f'/home/claude/bak/k5/{T}_ja_text.txt'): shutil.copy(d + 'ja_text.txt', f'/home/claude/bak/k5/{T}_ja_text.txt')
    J = open(f'/home/claude/bak/k5/{T}_ja_text.txt', encoding='utf-8').read().split('\n')   # always start from the pre-fix text
    tr = [' '.join(x) for x in zip(*(open(d + f'{l}_text.txt', encoding='utf-8').read().split('\n') for l in ('en', 'fr', 'de')))]
    out = []
    # 12-21: kana-only lines whose text is reprinted in a game with a kanji version take the game's own kanji spelling
    # (reprint_kanji.py; user, 12-21: "I thought we'd fixed this already. Can we do so now?")
    KJ = KANJI.get(T, {})
    J = [KJ.get(str(i), j) for i, j in enumerate(J)]
    for j, t in zip(J, tr):
        for a, b in SUB:
            pat = ('(?<!もっ)' if a == 'たいない' else '') + re.escape(a) + '(?![ゃゅょぁぃぅぇぉ])'
            j, k = re.subn(pat, b, j); n[a] += k
        for pat, b, tw in CHECKED:
            if re.search(pat, j) and re.search(tw, t, re.I):
                j, k = re.subn(pat, b, j); n[b] += k
        for pat, b in DIRECT:
            j, k = re.subn(pat, b, j); n[b if '\\' not in b else 'split Xタイプ'] += k
        out.append(j)
    open(d + 'ja_text.txt', 'w', encoding='utf-8').write('\n'.join(out))
print({k: v for k, v in n.items() if v})
