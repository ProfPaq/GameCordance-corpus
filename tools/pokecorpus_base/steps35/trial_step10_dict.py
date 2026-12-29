"""Trial, 12-29, of the near-synonym check of step 10: which near-synonyms the sources list for six of the seven words, and which of them the games use.
Sources, kept outside this repository (their terms do not allow passing the lists on, or ask for other conditions); folder $DICT_DIR:
  daijisen_near.tsv          word, near-synonym: Digital Daijisen as published on Kotobank, read entry by entry on 12-29
  bunruidb.txt               NINJAL's word list by meaning, Bunrui goihyou, enlarged and revised (github.com/masayu-a/wlsp); words of the same smallest group
  wn-data-jpn.tab            Japanese WordNet (Open Multilingual Wordnet 1.4); words of the same synsets, without the synsets of OUT
trial_step10_near.tsv: the near-synonyms that the games use, with Claude's reading of what they mean there (up to 20 lines per word).
sheets(sheet, S3, SUBJ) returns nothing and adds three sheets to the workbook of trial_step10.py. Not part of the method."""
import os, csv, io, re, collections
D = os.environ.get('DICT_DIR', ''); HERE = os.path.dirname(os.path.abspath(__file__))
OUT = set('06813310-n 01430447-v 01982866-v 00056334-v 01871349-a 06409752-n 01739814-v 01742726-v'.split())      # logarithm, mating, lifting up, breeding, lucrative, school composition, farming (2)
VAR = dict(x.split('>') for x in ('手なみ>手並み 手並>手並み 伎倆>技量 技倆>技量 力倆>力量 伎>技 もち味>持ち味 持味>持ち味 育くむ>育む 教えこむ>教え込む 教込む>教え込む やしない育てる>養い育てる 養育てる>養い育てる 育みそだてる>育み育てる '
     'はぐくみ育てる>育み育てる クオリティ>クオリティー クォリティー>クオリティー プロパティ>プロパティー レポルタージュ>ルポルタージュ 風変り>風変わり ひと癖>一癖 割の良い>割のいい わざ>技 得分・徳分>得分 徳用・得用>徳用 リポート・レポート>リポート '
     '発育する>発育 フィーチャ>フィーチャー フィーチュア>フィーチャー 特殊さ>特殊性 特異さ>特異性').split())
SKIP = set('その人の特徴 巧手 技工 手技 物柄 徴表 お株 体臭'.split())      # rare spellings and phrases of the wordnet
LAB = {'D': 'Daijisen', 'N': 'NINJAL', 'W': 'WordNet'}
def collect(words):
    src = {w: collections.OrderedDict() for w in words}
    def add(w, x, s):
        x = VAR.get(x, x)
        if x != w and x not in SKIP: src[w].setdefault(x, set()).add(s)
    for l in open(os.path.join(D, 'daijisen_near.tsv'), encoding='utf-8'):
        w, x = l.rstrip('\n').split('\t')
        if w in src: add(w, x, 'D')
    B = [r for r in csv.reader(io.StringIO(open(os.path.join(D, 'bunruidb.txt'), 'rb').read().decode('cp932')))]
    for w in words:
        g = {tuple(r[7:10]) for r in B if r[12] == w}
        for r in B:
            if tuple(r[7:10]) in g and r[2] != '2': add(w, r[12], 'N')
    syn = collections.defaultdict(list)
    for l in open(os.path.join(D, 'wn-data-jpn.tab'), encoding='utf-8'):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 3 and p[1].endswith('lemma'): syn[p[0]].append(p[2])
    for s, v in syn.items():
        for w in words:
            if w in v and s not in OUT:
                for x in v: add(w, x.replace('+する', ''), 'W')
    return src
KANA = {}
for row, vs in (('', 'あ a い i う u え e お o'), ('', 'か ka き ki く ku け ke こ ko さ sa し shi す su せ se そ so た ta ち chi つ tsu て te と to な na に ni ぬ nu ね ne の no は ha ひ hi ふ fu へ he ほ ho ま ma み mi む mu め me も mo や ya ゆ yu よ yo ら ra り ri る ru れ re ろ ro わ wa を o ん n'),
                ('', 'が ga ぎ gi ぐ gu げ ge ご go ざ za じ ji ず zu ぜ ze ぞ zo だ da ぢ ji づ zu で de ど do ば ba び bi ぶ bu べ be ぼ bo ぱ pa ぴ pi ぷ pu ぺ pe ぽ po ゔ vu')):
    v = vs.split(); KANA.update(zip(v[::2], v[1::2]))
def roma(k):
    k = ''.join(chr(ord(c) - 96) if 'ァ' <= c <= 'ヶ' else c for c in k); o = ''; i = 0
    while i < len(k):
        c, n = k[i], k[i + 1:i + 2]
        if c == 'っ' and n in KANA: o += {'c': 't'}.get(KANA[n][0], KANA[n][0]); i += 1; continue
        if c == 'ー': o += o[-1:]; i += 1; continue
        if c == 'ん' and n and n in 'あいうえおやゆよ': o += "n'"; i += 1; continue
        if n and n in 'ゃゅょ' and c in KANA: b = KANA[c]; o += (b[:-1] if b in ('shi', 'chi', 'ji') else b[:-1] + 'y') + {'ゃ': 'a', 'ゅ': 'u', 'ょ': 'o'}[n]; i += 2; continue
        if n and n in 'ぁぃぅぇぉ' and c in KANA: o += (KANA[c][:-1] or 'w') + {'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o'}[n]; i += 2; continue
        o += KANA.get(c, c); i += 1
    return o
# reading and gloss where JMdict (jamdict) has none, or another word's
BY_HAND = {q.split('|')[0]: q.split('|')[1:] for q in '''特有性|とくゆうせい|distinctiveness
傾向性|けいこうせい|tendency
傾性|けいせい|inclination
固有性|こゆうせい|inherent nature
身上|しんじょう|strong point, merit
天分|てんぶん|natural gift
形質|けいしつ|form and nature; inherited trait
論説文|ろんせつぶん|essay, expository writing
誘掖|ゆうえき|leading and helping
育み育てる|はぐくみそだてる|foster and raise
鞠育|きくいく|bringing up
分けても|わけても|above all
異相|いそう|unusual looks
利沢|りたく|profit, favour
得利|とくり|profit
得るところ|えるところ|what one gains from something
両得|りょうとく|double gain
食わせる|くわせる|feed, support
妙手|みょうしゅ|master hand; brilliant move
教習|きょうしゅう|training, lessons
殊に|ことに|especially
ことさら|ことさら|deliberately; particularly
仕付ける|しつける|discipline
立ち技|たちわざ|standing techniques (judo, wrestling)
合わせ技|あわせわざ|two half-points together make a win (judo)
特異|とくい|unique, peculiar
性向|せいこう|inclination
訓育|くんいく|character training, discipline
薫育|くんいく|moral influence
ガラパゴス化|がらぱごすか|developing apart from the rest of the world
これと言う|これという|in particular
埋め草|うめくさ|filler
黒字|くろじ|surplus
養護|ようご|protective care
利金|りきん|interest, profit'''.split('\n')}
def entry(x):
    if x in BY_HAND: return BY_HAND[x]
    from jamdict import Jamdict
    global J
    try: J
    except NameError: J = Jamdict()
    es = J.lookup(x).entries
    for e in es:
        ks, rs = [str(k) for k in e.kanji_forms], [str(k) for k in e.kana_forms]
        if x in ks or (x in rs and (not ks or not re.search(r'[\u4e00-\u9fff]', x))): return [rs[0] if x in ks else x, '; '.join(re.sub(r'\s*\([^)]*\)', '', g.text) for g in e.senses[0].gloss[:2])]
    return ['', '']
ROMA = dict(q.split('|') for q in '''手塩に掛ける|teshio ni kakeru
教鞭を執る|kyouben o toru
殊の外|koto no hoka
これと言う|kore to iu
得るところ|eru tokoro
学位論文|gakui ronbun
学術論文|gakujutsu ronbun
セールスポイント|seerusu pointo
ストロングポイント|sutorongu pointo
一種独特|isshu dokutoku
育み育てる|hagukumi sodateru
養い育てる|yashinai sodateru
割のいい|wari no ii
分けても|wakete mo
殊に|koto ni'''.split('\n'))
NOTE = {('特性', 'アトリビュート'): 'Only in a leftover test menu (Diamond/Pearl to HeartGold/SoulSilver).', ('特殊', '特異'): 'Only in 特異点 (tokuiten, singularity), once.', ('育てる', '養護'): 'Only in 養護教諭 (yougo kyouyu, school nurse).', ('得', '益'): 'Only inside 利益 (rieki) and 有益 (yuueki).', ('レポート', 'リポート'): ''}
SENSES = [
 ('技', '1', 'A set way of doing something; a craft; skill', 'Daijisen, Nikkoku', 'Rare: a gardener\'s 技, built up by gardening (X/Y)'),
 ('技', '2', 'In sumo, judo and the like: a set movement that beats the opponent', 'Daijisen, Nikkoku', 'Nearly all uses: a Pokémon\'s move'),
 ('特性', '1', 'What only the thing itself has by nature; also its own good quality', 'Daijisen; Nikkoku has it from 1881, in a glossary of philosophy', 'The game term Ability, from Ruby/Sapphire on. In Red/Blue, Yellow and Gold/Silver the three uses counted are another word, 特製 (tokusei, custom-made)'),
 ('レポート', '1', 'A written report of a survey or study; a student\'s paper', 'Daijisen, Nikkoku', '34 of 222 lines have "report" in the English, senses 1 and 2 together'),
 ('レポート', '2', 'A news report from the scene', 'Daijisen, Nikkoku', 'See sense 1'),
 ('レポート', '–', 'Saving a game', 'In neither dictionary', '169 of 222 lines have "save" or "progress" in the English. The games explain it themselves: セーブするには ポケモンレポート こまめに かくと いいなり (seebu suru ni wa Pokemon repooto komame ni kaku to ii nari, "to save, it is good to write your Pokémon Report often"), Red/Blue'),
 ('育てる', '1', 'Look after a living thing until it is grown', 'Daijisen', 'Pokémon (most lines), Berries, vegetables, flowers, children'),
 ('育てる', '2', 'Teach and train someone until they are good at it', 'Daijisen', 'Pokémon; Trainers: 立派な トレーナーを 育てるため (rippa na toreenaa o sodateru tame, "to raise fine Trainers"), Pokémon XD'),
 ('育てる', '3', 'Make an organisation grow; foster an idea', 'Daijisen', 'Friendship: 時間を かけて 育てないとね (jikan o kakete sodatenai to ne, "it takes time to grow"), X/Y'),
 ('育てる', '4', 'Old: tame; flatter', 'Daijisen', 'Not seen'),
 ('特殊', '1', 'Clearly different in nature from the rest', 'Daijisen', 'About 105 of 171 lines have the ordinary word (senses 1 and 2), mostly of a liquid, a motor, a ball'),
 ('特殊', '2', 'With a limited function or purpose; specialised', 'Daijisen', 'See sense 1'),
 ('特殊', '3', 'Holding only within a limited range; 4: a term of logic', 'Daijisen', 'Not seen'),
 ('特殊', '–', 'The game term Special (stat, class of moves)', 'In no dictionary', 'About 60 of 171 lines'),
 ('得', '1', 'Gain, profit; being to one\'s advantage', 'Daijisen', '157 of 220 lines are the heading of the signs, お得な掲示板 (otoku na keijiban, "a notice board worth your while"); the others are mostly bargains and hints worth knowing'),
 ('得', '2', 'Old: success; 3: a Buddhist term', 'Daijisen', 'Not seen'),
 ('得', '–', 'Tip, advice', 'In no dictionary', 'Only in the translations of the sign heading. The games have other words for it: アドバイス (adobaisu) 203 uses, ヒント (hinto) 201, こつ (kotsu) 135')]
LINK = {'技': 'https://kotobank.jp/word/%E6%8A%80-472037 ; https://kotobank.jp/word/%E6%A5%AD-61354', '特性': 'https://kotobank.jp/word/%E7%89%B9%E6%80%A7-582658', 'レポート': 'https://kotobank.jp/word/%E3%82%8C%E3%81%BD%E3%83%BC%E3%81%A8-3220852',
        '育てる': 'https://kotobank.jp/word/%E8%82%B2%E3%81%A6%E3%82%8B-554538', '特殊': 'https://kotobank.jp/word/%E7%89%B9%E6%AE%8A-582581', '得': 'https://kotobank.jp/word/%E5%BE%97-438142'}
SHORT = {
 '技': 'The dictionaries have the sense of the games: in sumo and judo a set movement that beats the opponent. No near-synonym in the games is used for a named move; テクニック (tekunikku) 92, 腕前 (udemae) 86 and 手並み (tenami) 21 mean skill.',
 '特性': 'What only the thing itself has by nature. Nearest words in the games: 特徴 (tokuchou) 100, 性質 (seishitsu) 91, 個性 (kosei) 40.',
 '能力': 'Not looked up again. Daijisen lists it as a near-synonym of 特性.',
 'レポート': 'No dictionary has "save the game"; that sense is the games\' own, in about three quarters of the lines. Nearest words in the games: 報告 (houkoku) 243, 報告書 (houkokusho) 17.',
 '育てる': '"Train someone until they are good at it" is a dictionary sense, beside "raise". So trainieren and entraîner translate a sense that the word has. Nearest words in the games: 育成 (ikusei) 31, 育む (hagukumu) 23, 鍛え上げる (kitaeageru) 21. 飼育 (shiiku), keeping animals, is in no game text.',
 '特殊': 'Different in nature, or made for a limited purpose. Nearest words in the games: 特別 (tokubetsu) 396, スペシャル (supesharu) 67, 独特 (dokutoku) 36.',
 '得': 'Gain, advantage. No dictionary has "tip"; that comes from the translations of the sign heading. Nearest word in the games: 有利 (yuuri) 92.'}
def tables(S3, words):
    src = collect(words); N = list(csv.DictReader(open(os.path.join(HERE, 'trial_step10_near.tsv'), encoding='utf-8'), delimiter='\t')); used = {(r['word'], r['near']) for r in N}
    for r in N: assert r['near'] in src[r['word']], (r['word'], r['near'])
    lab = lambda w, x: ', '.join(LAB[s] for s in 'DNW' if s in src[w][x]); A = []; U = []
    for r in N:
        q = S3.get(r['counted_as'] or r['near']); own = r['uses']
        n = int(own) if own.isdigit() else own if own else int(q['count'])
        rate = '' if own and not own.isdigit() or r['same'] == 'no' and 'another word with the same' in r['in_the_games'] or not q or own == '0' or not float(q['general_rate_per_million']) else float(q['general_rate_per_million'])
        A.append([r['word'], r['near'], r['romaji'], r['gloss'], lab(r['word'], r['near']), n, rate, r['in_the_games'], r['same'], r['note']])
    o = {w: i for i, w in enumerate(words)}; A.sort(key=lambda a: (o[a[0]], ('yes', 'partly', 'no').index(a[8]), -int(str(a[5]).split()[0])))
    miss = []
    for w in words:
        for x in src[w]:
            if (w, x) in used: continue
            k, g = entry(x); q = S3.get(x)
            if q: miss.append((w, x, q['count']))
            U.append([w, x, ROMA.get(x) or roma(k), re.sub(r'\s+', ' ', g).strip(), lab(w, x), NOTE.get((w, x), '')])
    return A, U, miss
