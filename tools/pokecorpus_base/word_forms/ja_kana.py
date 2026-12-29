"""Japanese words written in kana in another way than the base counts them (new, 12-27): writes inputs/word_forms_ja.tsv, read by
ja_fixes.py (step 6f). Found by listing every kana form of the counted text that no word list has, and every word written in katakana
that JMdict has in hiragana only, each with its line and the English word linked to it (the lists were read by Claude).

HAND  ordinary words in katakana (オヤブン: 親分, boss; ジャマモノ: 邪魔者, nuisance), speech in katakana that ja_kata.py left alone (タチサレ:
      立ち去る, begone; シマシタ: する), a word with its particle or ending (さまの: 様). Two words: both are counted.
LONG  drawn-out and shouted words: a long mark, a small tsu or a small vowel that only lengthens the letter before it left out, when what
      is left is a word or name (ストーップ: ストップ; グリーンッ: グリーン; ダイゴッ: ダイゴ, Steven). The longest such word. Where the word left is one
      written with kanji, only what HAND has. NOT: words that only look like one.
SPELL one word written with other kanji or other endings: 子守唄 and 子守歌 (lullaby), 探求心 and 探究心, 生息 and 棲息, 任す and 任せる. Found by listing
      every JMdict entry of which the counted text has two kanji spellings, and every verb in -eru beside one in -u (all read). Under the spelling
      the games use more. Not joined: words JMdict only shares a rare reading for (街 and 町), and different kanji for shades of one word that
      UniDic keeps apart (解ける and 溶ける, 初め and 始め). 釣る (to fish) stood under three words: UniDic files it under 吊る (to hang), the kana
      tagger under 釣る and 釣れる; only what is written 吊 stays 吊る (ja_fixes.py, others.py). (12-29, user) 街 counts under 町: both are
      machi, and town and ville stand for both (step 9 trial); from the next count on.
Names stay as they are written (rulebook 5.9a: names are not merged)."""
import collections, csv, gzip, os, pickle, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, joinnames as JN
from jamdict import Jamdict
HAND = dict(x.split('>') for x in """
オヤブン>親分 ナマイキ>生意気 ゴキゲン>御＋機嫌 ヒジュツ>秘術 オシマイ>御＋仕舞い コッチ>此方 スミゴコチ>住み心地 ジャマモノ>邪魔者 ゲンコツ>拳骨 モッカン>木簡 イジワル>意地悪 モット>もっと クルシイ>苦しい
イッパツ>一発 キアイ>気合い ツミ>罪 ミブリ>身振り アカン>あかん マルゴシ>丸腰 ニンショウ>認証 コダイ>古代 クレル>呉れる キモ>肝 ムネ>胸 ハンセイ>反省 ハッケン>発見 セツジョク>雪辱 スッパイ>酸っぱい シナイ>為る シタイ>為る
カンカク>感覚 オモカジ>面舵 イカガ>如何 アネゴ>姉御 アイショウ>相性 ヨカン>予感 モドキ>擬き マテ>待つ ピリカラ>ぴり辛 ヒレツ>卑劣 ハヤク>早い ナンカ>なんか ナシ>無し ドンナ>どんな ドンゾコ>どん底 ダイニ>第二 ダイゴミ>醍醐味
タスカル>助かる タカラモノ>宝物 ソヤツ>其奴 ゼッコウチョウ>絶好調 ゼッコーチョー>絶好調 スッゴイ>凄い スッゲエ>凄い スッゲー>凄い スッゲ>凄い スゴッ>凄い ショクアタリ>食中り シュミ>趣味 サラバ>さらば サジ>匙 サイアク>最悪 コマル>困る
コグ>漕ぐ カンセイ>感性 カイハツ>開発 カイジョ>解除 オッシャル>仰る ウツワ>器 イッピキ>一匹 イクゾ>行く いくぞ>行く アッチコッチ>彼方此方 アサメシマエ>朝飯前 ヨカッ>良い ヤリ>槍 ヤメロ>止める ヤミツキ>病み付き ヤガッ>やがる モノサシ>物差し
モトム>求める ムコ>婿 ミゾ>溝 ミジュク>未熟 ミガキ>磨き マンネン>万年 マグレ>まぐれ マカセ>任せる ボウヤ>坊や ヘンテツ>変哲 フキゲン>不機嫌 フカサ>深い ビミョー>微妙 ヒネリ>捻り ヒツヨウ>必要 バーカ>馬鹿 バカーッ>馬鹿 バカー>馬鹿 バカリ>ばかり
バアイ>場合 ハンノウ>反応 ハジマリ>始まり タネ>種 コウハイ>後輩 トリコ>虜 ナウイ>ナウい ブキミ>不気味 アカシ>証し ヨイ>良い チナミ>因み ソナタ>其方 スデ>素手 ジキ>時期 オノレ>己 シゲキ>刺激 サイセイ>再生 オバケ>御化け
オカミサン>女将＋さん ワカラン>分かる オキャクサマ>御＋客＋様 スンバラシイ>素晴らしい キモチイイ>気持ち＋良い フダ>札 イイキモチ>良い＋気持ち オバチャン>伯母＋ちゃん ヤツラ>奴＋等 サレル>為る ショウチクバイ>松竹梅 オチャメ>御＋茶目 マドリ>間取り サンサン>燦々 ワルガキ>悪ガキ
マネッコ>真似っこ ハラヘッタ>腹＋減る ハラヘッタゾ>腹＋減る ブツカリゲイコ>打つかり稽古 ゴメンナサイ>御免＋為さる ゴメンネ>御免 ゴベンネ>御免 ゴメーン>御免 ゴメ>御免 オヤスミ>御＋休み トリカジ>取り舵 トリハダ>鳥肌 ニニン>二人 カイカン>快感 オサラバ>さらば
オロカモノ>愚か者 ニュウキョシャ>入居＋者 ヨウコソ>ようこそ オアズケ>御＋預ける イツモイツモ>何時＋も デショウ>です カカリチョウ>係長 ウメェ>旨い ウメー>旨い コノヘン>此の＋辺 イバショ>居場所 ドウシテ>どう＋為る オコサマ>御＋子＋様 キニイル>気＋入る キニイッタ>気＋入る
イイカンジ>良い＋感じ イッショ>一緒 ゴクジョウ>極上 ニッコウ>日光 ナンダ>何 ドーゾ>どうぞ ドスコイ>どすこい トンチ>頓知 トカイ>都会 テッパン>鉄板 ツカレ>疲れ チョウゼツ>超絶 チャント>ちゃんと チカイ>近い ダンゼン>断然 ダマレ>黙る ダテ>伊達 ダセ>出す
ダイカンゲイ>大歓迎 タノシミ>楽しみ タチイリ>立ち入る ソマツ>粗末 ソウナン>遭難 スレスレ>擦れ擦れ スッゴク>凄い スゴウデ>凄腕 スカンピン>素寒貧 スイアツ>水圧 ジリョク>磁力 ジョジョ>徐々 シブ>渋い シビレル>痺れる シカタ>仕方 サイキョー>最強
コバン>小判 コジマ>小島 ゲンカイ>限界 デッケー>でかい デッケェ>でかい クチベタ>口下手 クッソ>くそ クソー>くそ クソッタレ>糞垂れ キンシ>禁止 キョダイ>巨大 キュウカク>嗅覚 キャシャ>華奢 キマワシ>着回し ガンバロー>頑張る ガンバレー>頑張る ガムシャラ>我武者羅
カンリ>管理 カンケイシャ>関係者 カイテキ>快適 カイシ>開始 オンド>温度 オモウ>思う オハヨ>御早う オッシャレ>御洒落 オシャレー>御洒落 オソレ>恐れ オクサマ>奥様 オカズ>御数 オオイ>多い オイシイ>美味しい オイシー>美味しい ウレシイ>嬉しい イレバ>入れ歯 イツ>何時
イダイ>偉大 イガイ>以外 アネキ>姉貴 アゲル>上げる アガレ>上がる キミ>君 キミィ>君 キミー>君 チミ>君 チミチミ>君 ボク>僕 タブン>多分 タチサレ>立ち去る カイキ>回帰 スイサン>推参 ダメッ>駄目 ダメー>駄目 ダメェ>駄目 ヤダー>嫌 ヤダヤダ>嫌 ヤバッ>やばい ヤバーッ>やばい
ヤベェ>やばい ヤベー>やばい ヤベッ>やばい ヤッベー>やばい ヤッベ>やばい マブ>まぶい カワ>可愛い カワイイー>可愛い キレイー>奇麗 キレイダナオイ>奇麗 ニッッガイッ>苦い スッッパイ>酸っぱい サッスガ>流石 スゲーーー>凄い ヒミツー>秘密 シアワセー>幸せ しあわせー>幸せ イチバーン>一番
ステキー>素敵 キモチー>気持ち アッツアツ>熱々 バクハツー>爆発 ウッキウキ>浮き浮き サヨウナラー>さようなら メーガネ>眼鏡 ホッント>本当 カンジー>感じ ーカンジ>感じ キノーミ>木の実 アチーッ>熱い アマッ>甘い イテテ>痛い イテテテ>痛い イタッ>痛い ナーイ>無い イナーイ>居る イナイ>居る
サイッコー>最高 サイコーッ>最高 ジンジョー>尋常 シショー>師匠 ししょー>師匠 ラクショー>楽勝 ユーカイ>誘拐 ソーカイ>爽快 ソーシツ>喪失 ソーコ>倉庫 キョーイク>教育 ソーソー>然う然う ソーユー>然う＋言う ナニー>何 ネーコ>猫 ビルー>ビル ジムー>ジム マオー>マオ ベルゥッ>ベル ボスゥ>ボス
ボスー>ボス ヌシー>主 ワニッ>鰐 ルカーッ>ルカ フーーーム>ふむ キター>来る キターーーーーーーー>来る マース>ます シェーキ>シェイク クィック>クイック マヨネィィーズ>マヨネーズ ナーィス>ナイス スタートゥ>スタート ブォーッツ>ブーツ スィーツー>スイーツ オッケィ>オッケー
ーポケモン>ポケモン ーオタカラ>オタカラ ープレゼント>プレゼント ーディスク>ディスク ーカッコ>格好 ーキカイ>機械 ーフンイキ>雰囲気 ードキドキ>どきどき ーワケ>訳 ーヤツ>奴 ーデス>です ーカオ>顔 ーイイ>良い ーコト>事 ーサマ>様 ーワザ>技 ーイケ>行く
シマシタ>為る クルナ>来る クルナッ>来る ムリムリ>無理 ムリー>無理 ハズナノーニ>筈 ダイオウノ>大王 ミテ>見る メガイタソー>目＋痛い マブシイゼ>眩しい マケルナ>負ける ポンポンガ>ぽんぽん ヌレルゼカエレヨ>濡れる＋返る ダサダサ>ださい ダセェ>ださい キマシタ>来る イラナイヨ>要る
オンセイクイズニ>音声＋クイズ シテキタ>為る＋来る サレマシタ>為る サレテ>為る サレ>為る シテヤッタリ>為る＋遣る シテ>為る シロ>為る コーガモノ>甲賀＋者 イガモノ>伊賀＋者 イイモノ>良い＋物 アリマセーン>有る キテナイ>来る キテル>来る キテルー>来る ワレノ>我 ワタシタチワ>私＋達 わたしは>私 わしは>わし あたしたちは>私＋達
ヨウケンハ>用件 ヤッテキマッシャー>遣る＋来る ミラレタラ>見る ミトメテヤルゼ>認める ミズアタリニ>水中り ミキレマクリダガンバレ>見切れる＋頑張る ミキレテンナ>見切れる ミキレテルゾ>見切れる ミイダセズトモ>見出だす マイッチマッテルダ>参る マイチルゼ>舞い散る フツウノフウケイ>普通＋風景
フタツノ>二＋つ ネライスギダゼ>狙う＋過ぎる ネムイゼ>眠い ニゲテ>逃げる ナニシテ>何＋為る ドヒョウハ>土俵 ドウヤルンダ>どう＋遣る ソロッテイルノダヨ>揃う スルカノオ>為る シマスネ>為る シマス>為る シテルカ>為る シテル>為る シテルノ>為る シテクダサイヨ>為る＋下さる シタイゾ>為る シタイッ>為る
シツジニ>執事 コノクニキテ>此の＋国＋来る クレタマエヨ>呉れる キリヤデー>霧 キマス>来る キタエシ>鍛える オレコイツモッテル>俺＋此奴＋持つ オレオレ>俺 オレウツッテルカモ>俺＋写る エンポウニ>遠方 ウシロカ>後ろ イナカッタ>居る イヨロシク>宜しい アゲルーノ>上げる スーパーストリングノ>スーパーストリング
いるの>居る さいごの>最後 ワザマシマシ>技 ヨソクデキナイ>予測＋出来る ヤメヤメ>止める ムダムダ>無駄 ミーツケタ>見付ける ミーッケ>見付ける ミーテ>見る ミテクダサーイ>見る＋下さる マズマズネ>まずまず マケテ>負ける ハッシンオンノ>発信音 ニンゲンコクホー>人間国宝 ナイスネ>ナイス トドキシ>届く
デマシタ>出る デテキタ>出る＋来る デタヨー>出る デタデー>出る ツヨイナ>強い ソンザイヒテイ>存在＋否定 スベテワ>全て シンカサセルト>進化 セイギナリキラ>正義 サセラレタノデス>為る サセルニハ>為る コンニャロー>此の＋野郎 ココデ>此処 クヤシカッタラ>悔しい カエルゾ>返る カイリキヲ>怪力 オノリクダサイ>御＋乗る＋下さる
エスパーポケモンニ>ポケモン イッテナカッタヨ>言う イイヤツ>良い＋奴 イカンイカン>行く イケマセンナァ>行く アタシゃ>私 アヂヂッ>熱い よっろしっくね>宜しい でごじゃる>御座る からは>から びっちょり>びっしょり みゅーじかるで>ミュージカル えねるぎい>エネルギー そよふく>戦ぐ＋吹く
さまの>様 さまも>様 さんも>さん までは>まで ままでは>侭 つかいの>使い かせには>博士 こぞうの>小僧 であった>であった オヤァイッ>オヤァイッ かぐま>家具 ごつめ>ごつい すっぽかし>素っ放かす できへん>出来る ほっかほか>ほかほか からっから>からから オーカルチャー>オーカルチャー
ウオーッス>ウオーッス ウッス>ウッス ウスッ>ウスッ ウース>ウース イエー>イエー イエーッ>イエーッ スリーッ>スリー ユメユ>ユメユ ムッカー>ムッカー ヒヨッ>ひよ トトッ>トトッ キャンッ>キャンッ のーぷろぶれむ>ノープロブレム ぱわふる>パワフル すとーん>ストン ヒマヒマ>暇 シブサ>渋い オトク>御＋得 オゲンキデスカ>御＋元気 メンドクサイ>面倒＋臭い オカワリ>御＋代わり ミソ>味噌 イイコ>良い＋子 ガイコクジン>外国人 オマカセ>御＋任せる オジャマ>御＋邪魔 ゴチソウ>御＋馳走 ジクウ>時空 ミダレ>乱れる オウギ>扇
オレタチ>俺＋達 コッパミジン>木っ端微塵 バカウケ>馬鹿受け ソシタラ>そうしたら カタクリコ>片栗粉 フリョ>不慮 イツツボシ>五つ星 フタツボシ>二つ星 ヒトツボシ>一つ星 ムツボシ>六つ星 ナナツボシ>七つ星 セツナサ>切ない
御生>ミアレ 終>対 さきは>先 じゅくの>塾 だんの>団 ための>為 かんでも>何 もこおの>もこお もこおが>もこお もこおも>もこお たままの>侭
グラーッス>グラス ボンバァー>ボンバー カッコイー>カッコイイ ソウカー>そう ファイヤーッ>ファイヤー ストラーーイク>ストライク オウジ>王子 ハナゾノ>花園 ミカツキ>三日月 カワベ>川辺 オガワ>小川 タイコウボウ>太公望 ホッキョク>北極
ザマス>ざます ゴワス>ごわす
モー>モー ツウ>通 ラチ>埓 モチ>勿論 イタ>板 ウキ>浮き デキ>出来 サシ>差し カケ>賭け バチ>罰 コー>こう クライ>くらい スグ>スグ モシ>モシ ナント>なんと ムシャ>ムシャ スル>為る クル>来る イキ>イキ カイセキ>懐石 キタ>来る ベキ>べし タル>タル
""".split())
NOT = set("""がっくし ディアー ちゃっちゃ ちゃっちゃっ ユリーカ きょーん ふえーん フェルマー おっかあ チェース プーラー メェール ブービィ るぅーるぅー ウィール エンディー エイコー クレター コウダック スメーシー ディーア ナマーーーー ブロォース ポーリーヌ
マントォ ムショー モックリ ラーチ ゾウーン ゲンドー キーック ウォーリー シーナー ビトー マイティ ガクジー クロォース クロォス ソーッス フィーフィー ボウオーン ギッシュ ピカーチ バリキィ ヒリキィ ドクケェ デグチィ デンパァ
マルティニーク ウォーリアー カートリ カートリッ アートス アッラン ジューリア スパーナ セビーチェ パーパー ポーリン メールビル リロール イシュー ハイポー コンビィ モンボー チャレンジー ターンターン ニャーア シィーッ ブルーッ
コクービー シャクシー シーキン スタリー リキィン リィイン カジーツ オオォォン カムゥル ゴーストォ ヤドーン ルリリー ポリゴーン ースノー ファッサー""".split())
kata = lambda x: ''.join(chr(ord(c) + 96) if '\u3041' <= c <= '\u3096' else c for c in x)
hira = lambda x: ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in x)
KANA = re.compile('[\u3041-\u3096\u30a1-\u30fa\u30fc・]+'); KATA = re.compile('[\u30a1-\u30fa\u30fc]+'); M = set('ーッァィゥェォ'); VOWEL = {}
for row, v in (('アカガサザタダナハバパマヤラワャァヮ', 'ァ'), ('イキギシジチヂニヒビピミリィ', 'ィ'), ('ウクグスズツヅヌフブプムユルュゥヴ', 'ゥ'),
               ('エケゲセゼテデネヘベペメレェ', 'ェ'), ('オコゴソゾトドノホボポモヨロヲョォ', 'ォ')):
    for ch in row: VOWEL[ch] = v
def drop(w, i):
    """may the sign at i be left out: a long mark, a small tsu, a small vowel that only lengthens"""
    if w[i] in 'ーッ': return True
    j = i - 1
    while j >= 0 and w[j] in 'ーッ': j -= 1
    return w[i] in 'ァィゥェォ' and j >= 0 and VOWEL.get(w[j]) == w[i]
def shorter(c, w):
    i = 0
    for k, ch in enumerate(w):
        if i < len(c) and c[i] == ch: i += 1
        elif not drop(w, k): return False
    return i == len(c)
def main():
    n = collections.Counter(); na = collections.Counter(); surf = collections.defaultdict(collections.Counter)
    K = pickle.load(gzip.open(C.p('kinds', 'kinds.pkl.gz')))
    for g in C.ORDER:
        if not os.path.exists(C.p('tok', f'{g}.pkl.gz')): continue
        FO = pickle.load(gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz')))
        for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
            if uid not in FO: continue
            for t, w in zip(rec.get('ja', ()), FO[uid][0]):
                if w and '〈' not in w:
                    na[w] += 1
                    if KANA.fullmatch(w): n[w] += 1
                    if KANA.fullmatch(t[0]): surf[hira(t[0])][w] += 1
    old = {r['form']: r for r in csv.DictReader(open(OUT, encoding='utf-8'), delimiter='\t')} if os.path.exists(OUT) else {}
    con = sqlite3.connect(Jamdict().db_file)
    as_written = {r[0] for r in con.execute('SELECT text FROM Kana')}; kn = {kata(x) for x in as_written}
    gen = {r['word']: float(r['rate_per_million'] or 0) for r in csv.DictReader(open(os.path.join(C.GC, 'general_corpus_ja.tsv'), encoding='utf-8'), delimiter='\t')}
    names = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_katakana_names.tsv'), encoding='utf-8'), delimiter='\t')}
    pk = {s: JN._canon('pokémon', e, 'ja') for (k, e), v in JN.NAMES.items() if k == 'pokémon' for s in v.get('ja', ())}
    words = {w for w in kn | {kata(w) for w in gen if KANA.fullmatch(w)} | names if KATA.fullmatch(w) and len(w) > 2}
    idx = collections.defaultdict(list)
    for w in words: idx[''.join(c for c in w if c not in M)].append(w)
    rows = [(w, t.replace('＋', ' '), 'hand', n[w] or na[w]) for w, t in HAND.items() if t != w and (n[w] or na[w])]
    for w, c in n.items():
        k = kata(w)
        if w in HAND or w in NOT or k in kn or w in gen or w in names: continue
        cs = [x for x in idx.get(''.join(ch for ch in k if ch not in M), ()) if x != k and shorter(x, k)]
        if not cs: continue
        b = max(cs, key=lambda x: (len(x), n.get(x, 0) + gen.get(x, 0)))
        if b in pk: t = pk[b]
        elif surf.get(hira(b)): t = surf[hira(b)].most_common(1)[0][0]                      # as the base counts it: カチカチ under かちかち
        else: t = b if b in as_written or b in names or b in gen else hira(b)
        if t in {x[0] for x in rows}: t = dict((x[0], x[1]) for x in rows)[t]
        if re.search('[\u4e00-\u9fff]', t) or t == w: continue      # a word with kanji: HAND only
        rows.append((w, t, 'long', c))
    rows += [(w, t, 'spelling', na[w]) for w, t in SPELL.items() if na[w]]
    for w, r in old.items():                                          # rows whose form the base no longer has, because it follows this table
        if w not in {x[0] for x in rows}: rows.append((w, r['counts_as'], r['reason'], int(r['uses'])))
    rows.sort(key=lambda r: (-r[3], r[0]))
    with open(OUT, 'w', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow(['form', 'counts_as', 'reason', 'uses']); wr.writerows(rows)
    print(len(rows), 'forms', sum(r[3] for r in rows), 'uses', collections.Counter(r[2] for r in rows))
    allf = collections.Counter()
    for c in surf.values(): allf.update(c)
    V = pickle.load(open('/home/claude/base/variants/ja_vocab_kanji.pkl', 'rb')) if os.path.exists('/home/claude/base/variants/ja_vocab_kanji.pkl') else {}
    print('not in the base:', ' '.join(f'{r[0]}>{x}' for r in rows for x in r[1].split() if not (allf.get(x) or V.get(x) or '〈' in x)))
SPELL = dict(x.split('>') for x in """子守唄>子守歌 灯火>灯し火 石盤>石板 交じり合う>混じり合う 日日>日々 又又>又々 奧>奥 入用>入り用 流線形>流線型 探求心>探究心 星型>星形 何才>何歳 丸事>丸毎 胡坐>胡座
歯型>歯形 上書>上書き 棲息>生息 絶対絶命>絶体絶命 体形>体型 二又>二股 廃鉱>廃坑 跳び越える>飛び越える 吊る>釣る 釣れる>釣る 街>町 絡繰>絡繰り 現す>表わす 叩き落す>叩き落とす 戯事>戯言 効く>利く 不愛想>無愛想 無用心>不用心 一軒屋>一軒家 一切合財>一切合切 捨身>捨て身 皹>罅 街中>町中
合わす>合わせる 任す>任せる 食らわす>食らわせる 震わす>震わせる 煩わす>煩わせる 知らす>知らせる 張り巡らせる>張り巡らす 研ぎ澄ませる>研ぎ澄ます 揺らせる>揺らす 賑わせる>賑わす 負かせる>負かす 赴ける>赴く""".split())
OUT = os.path.join(C.HERE, 'inputs', 'word_forms_ja.tsv')
if __name__ == '__main__': main()
