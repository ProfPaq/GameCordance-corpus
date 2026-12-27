# builds inputs/ja_written_as.tsv: written | read_as | before | after | english | counts_as | joins
NEG=r'^(?:ない|な|なく|なかっ|なきゃ|なけれ|ねえ|ねぇ|ねー|ぬ|ん|なさ|なさそう|ず|ー)'
R=[]
def r(written, read_as, counts, before='', after='', english='', joins=0):
    for w in written.split():
        for a in read_as.split(): R.append((w,a,before,after,english,counts,joins))
# せい: 所為 (because of; imagination), 精が出る, 聖なる, ガラス製
r('せい','生 星 性 正','聖',after='^なる'); r('せい','生 星 性','精',after='^が$'); r('せい','性','製',before='ガラス$|コーポレーション$|カンパニー$')
r('せい','生 星 性','所為')
# しょうがない, and other しょう
r('しょう しょー しょうー','性 証 章 勝 将 正 賞','仕様',after='^(?:が|も)$'); r('しょう しょー','章 勝','-')
# laughter, cries and endings that stand under a word with kanji
r('ふ','負 歩 不','腑甲斐無い',after='^が$',english=r'pathetic|worthless|disappoint|useless|shame|apolog|weak',joins=2)
r('ふ','不 歩 負 二','-'); r('む','無 夢','-'); r('ぶ','部','武',after='^(?:を|に)$',english='fight'); r('ぶ','部 不','-')
r('おお','大','大',after='^(?:まちがい|むかし|たき|かみ|ぶたい|あわて|よろこび|いそぎ|だすかり|もり|あめ|ゆき|なみ|きな|さわぎ|うそ|うみ)'); r('おお','大 オオ','おお')
r('ほら','洞','ほら',english='!cave|cavern|hollow|burrow|den\\b'); r('ほれ','掘る','-',english='!\\bdig|dug|burrow|excavat')
r('はい','灰','-',after='^(?:ない|なかっ|なく|ねえ|ねぇ|ません)'); r('はい はいが','灰','-',english='!ash|soot|volcan'); r('はい','肺 敗','はい',english='!lung|breath|lose|lost')
r('から','空','-'); r('ちゃ','茶','-',before='^(?!お$)'); r('わ','輪','私',after='^たち'); r('わ','輪','-',english='!\\bring|circle|wheel|hoop|link')
r('けん','ケン','-'); r('けえ','濃い','-'); r('ちる','散る','-',english='^(?!.*(?:leaves|petal|scatter|fall))'); r('さい','最','際',before='(?:る|た|の|この|その)$'); r('さい','最','-'); r('さい','際','-',before='^(?!.*(?:る|た|の|この|その)$)')
r('ちょ','ちょ 一寸','チョビン',after='^び',joins=2); r('かん','完','感',after='^きわま'); r('かん','完','-'); r('ほん','掘る','-'); r('けろ','蹴る','-'); r('せん','線','-',before='^(?!いい$)',english='!\\blines?\\b|ray|beam|wire|stripe')
r('てろ','照る','-'); r('じっ','十','-'); r('うろ うりゃ うりゃー うりゃあ','売る','-'); r('はっ','八','-'); r('む','無','-')
r('は','派 坡 班','-'); r('は','波','-',english='!wave|surf|pulse'); r('は','葉','-',english='!lea(?:f|ves)'); r('は','刃','-',english='!blade|edge|sword|knife|scythe'); r('は','歯','-',english='!t(?:oo|ee)th|fang|\\bbit|jaw|chomp|gum')
r('やおや','八百屋','-',before='お$'); r('ろ','炉','-'); r('ろか','濾過','-'); r('ご','後','-',after='^(?:ゆっくり|じゃ|ざ|らん|よう|り)'); r('ご','語','-',before='^$|ご$|ー$|ん$')
r('さん','三','-',before='^$',english='!three|third|trio|triple'); r('つめ','爪','-',before='^(?:|の|は|を|に|と|が|この|その|まだ)$',english='!claw|nail|talon|hoo(?:f|ves)')
r('あら','粗い','あら',english='!rough|coarse'); r('がち','勝ち','がち',english='!\\bwin|\\bwon\\b|victor'); r('おっ','伯父','-',after='^しゃ')
r('ねぇ ねえ','姉','ねえ',before='^(?!お$)',after='^(?!さ|ち|ね|た|じゃ)',english="!sister|\\bsis\\b|\\bma'am|\\bmiss\\b")
r('しゃ','者','-',before='^$|っ$|よろ$|てい$|ヴィーナス$|しゃ$'); r('ごご','午後','-',english='!afternoon|noon|p\\.?m|evening'); r('せ','背','-',english='!\\bback|height|\\btall|spine|short')
r('もう','猛','もう',after='^(?!とっくん|ダッシュ|スピード|れんしゅう|こうげき|べんきょう|アタック|しゅう|れつ|プッシュ|チャージ|どく)',english='!fierce|furious|intens|ferocious')
r('い','異 意','-'); r('り','裏','-'); r('ず','図','-',english='!map|chart|diagram|drawing|figure'); r('ざ','座','-',english='!seat|throne|place'); r('だも','梻','-'); r('き','期','-'); r('〇','零','-')
r('いん','員','-',before='^(?!しんぱん|かかり|けんきゅう|かいしゃ|てん|しょく|だん)'); r('はん','半','反重力',after='^じゅうりょく',joins=1); r('はん','半','-',after='^(?!ズボン|ダース|ぶん|とし|にち|つき)')
r('はん','班','-'); r('くそう','臭い','糞'); r('おおお','覆う','-'); r('いない','以内','-',before='^(?!じかん|びょう|ふん|ぷん|時間|分|秒|日|にち|ターン|メートル|回)')
r('ごめ','米','御免'); r('こ','小','-',after='^(?!がら|ばしり|ばかり|いき)'); r('が','画','-'); r('やーん','遣る','-'); r('す','素','-'); r('うぅーん','運','-'); r('う','雨','-'); r('ようよう','漸う','-')
r('ほ','保','-'); r('ぶく','服','-'); r('び','美','-'); r('はねー','羽根','-'); r('のこ','鋸','-',english='!\\bsaw'); r('どーゆー','同友','-'); r('し','死','-',english='!\\bdie|dying|death|dead|kill|fatal')
r('ぎょ','魚','-'); r('うお うおぉぉ','魚','-',english='!fish'); r('イタ','板','-'); r('はは','母','-',english='!mother|\\bmom|\\bmum'); r('だね','種','-',english='!seed'); r('しょ','書 初','-'); r('おい','伯父','-')
r('むきー','向き','-'); r('ほろ','幌 掘る','-'); r('じ','自','-'); r('いっか','一家','-',before='^$|ま$|まっ$',english='!family|clan|household'); r('じーん','寺院','-'); r('おっ','億','-',english='!million|billion'); r('ダナ','棚','-')
r('しとら','湿る','-'); r('めー','名','-'); r('の','幅','-'); r('しい','敷く','-',before='^ただ'); r('かいな','腕','-',english='!\\barm'); r('くれる','暮れる','-',english='\\bgiv|gave|lend|help|\\blet\\b'); r('ども','友','-'); r('ふうん','不運','-')
r('おーす おーっす','押す','-'); r('どりゃ どりゃー とりゃ とりゃー','取る とる','-'); r('ひぃー','日','-'); r('がっ ガツ','月','-'); r('げ','下','-'); r('うきゃ','憂い','-'); r('かと','かっと','-'); r('ほい','其れ','-'); r('くれー','黒い','-',english='!black'); r('こは','請う','-',before='こ$')
r('せー','正','-',after='^の'); r('あい','合い','-',before='くださ$'); r('くり','繰り','-',before='ひっ$|ゆ$|じーっ$'); r('び','日','-',english='!day|sun|birth'); r('ばり','針','-',english='!needle|spike|pin'); r('へ','屁','-',english='!fart|gas|wind')
# another word
r('かけ','欠ける','駆ける',before='が$',after='^て$',english='\\brun|\\bran\\b|rush|dash'); r('かけ','欠ける','掛ける',english='!chip|crack|broken|fragment|missing|incomplete|lack')
r('だき','滝','頂く',before='^(?!いて$|て$)',english='!fall|cave'); r('しゅ','手','種',before='だま$|おおだま$'); r('しゅ','手','-',english='!hand'); r('み','未','身',after='^まもり'); r('み','未','-')
r('おかし','侵す','貸す',after='^(?:し|いたし)$'); r('おかし','侵す','菓子',english='candy|candies|sweets|snack|have one|want one|\\bone\\b'); r('おかし','侵す','犯す',before='を$'); r('やす','ヤス','安い',before='メガ$')
r('くだら','下る','下らない',after=NEG); r('つまら つまん 詰まら','詰まる','詰まらない',after=NEG); r('たまら たまん 堪ら','堪る','堪らない',after=NEG)
r('すま 済ま','済む','済まない',before='^(?!(?:気|き|きが|が|は|では|じゃ|に|だけで|と|も)$)',after=NEG); r('すま 済ま','済む','済まない',after=NEG,english='sorry|apolog|excuse|forgiv|pardon|thank|appreciat|regret|shame')
r('すみ すい 済み','済む','済まない',after='^ませ'); r('あざ','字','有り難う',after='^(?:っス|っす|ー|ざ)')
r('人型','人形','人型'); r('鑑','鏡','鑑'); r('隙','暇','隙'); r('推し','押す','推し'); r('推す 推さ 推せ 推そ','押す','推す'); r('強き','強気','強い'); r('赫','赤','赫月',after='^月',joins=1); r('討つ 討ち 討っ 討た 討て','打つ','討つ')
r('まじない','呪い 呪う','まじない'); r('まじか','間近','まじ',english='!\\bnear|close|approach|\\bsoon|almost'); r('にくい','憎い','難い',before='(?:り|え|け|き|し|み|れ|せ|べ|て)$',english='!hate|darn|rascal|devil')
r('キテル','来る','着る'); r('主に','主に','主',english='master|owner|\\blord'); r('まさしく','正しく','まさしく'); r('なさ','成す','為さる',after='^れ')
r('もっとも','最も','尤も',before='(?:ぜ|ね|よ|だ|が|な|わ|ぞ|す|た|い|の|か)$|^$',english='!\\bmost\\b|\\w+est\\b|ultimate|\\btop\\b|\\bbest\\b')
r('なっ なる なり','鳴る','生る',before='(?:が|の|も|は)$',english='^(?!.*(?:grumbl|rumbl|\\bring|sound|growl)).*(?:berr|tree|fruit|\\bcrop|ripen)'); r('まい まく まき まか まけ まこ','巻く','撒く',english='water|spray|scatter|sprinkl|soil|mulch|\\bsow|seed|spread|fertiliz|\\breap|\\bsand')
r('ばん','晩','番',english='!night|evening|dinner|supper'); r('たて','盾','立て',before='(?:り|し|え|み|き|れ|け|い|べ|せ|め)$',english='!shield'); r('いき','意気','行き',before='カイナ$|キナギ$|シティ$|タウン$|じま$')
r('いき','意気','息',before='むしの$|の$',english='\\bbug|breath|last leg'); r('いき','意気','-',before='て$|お$',after='^(?:な|なん)'); r('すん','澄む','-',before='何$|なに$'); r('すん','澄む','済む',after='^だ',english='!clear|unclouded|\\bpure|serene')
r('かわら','川原','瓦',english='brick|tile'); r('もっか','目下','一回',after='^い',joins=1); r('かい','下衣','甲斐'); r('がい','買い','甲斐'); r('なまっ なまる なまり','訛る','鈍る',english='!accent|dialect|drawl|twang')
r('いとも','最も','いとも'); r('いたい','致す','痛い'); r('むこう','無効','向こう',english='!invalid|\\bvoid|nullif|no effect|negat|cancel|disqualif'); r('ばー','場','婆',after='^(?:ちゃん|さん|さま)')
r('じーっ','爺','じっと',after='^(?!ちゃん|さん|さま)'); r('きかさ','利かす','聞かす'); r('いただき','頂','頂く'); r('しよう','使用','-',english='!\\buse|usage|using'); r('あみ','阿弥','編む'); r('きたへ','鍛える','北'); r('わらわ','童','妾')
r('だーく','抱く','ダーク'); r('アツ','アット','熱い'); r('ケツ','穴','尻'); r('きれー','切れ','綺麗'); r('ブチ','縁','斑'); r('がた','形','方',before='(?:あなた|あんた|みなさま|さま|みなさん|様|せんせい)$'); r('くだ','管','下さる',after='^(?:せえ|せー|せぇ|さ|せい)')
r('たより','頼る','便り',before='お$'); r('せんせい','先制','先生',after='^(?!こうげき|攻撃|の?つめ)'); r('よく','浴','良い'); r('ヒカリ','光','ヒカリ',after='^(?:くん|を)$'); r('ひかり','ヒカリ','光'); r('ウマ','馬','旨い',after='^(?:み|い|く|か|さ|そ)'); r('み','味','味')
r('さい','歳','歳')
r('くそう','臭い','くそ')
import csv, os
rows=[x for x in R if not (x[1]==x[5] and x[0]!='おお')]
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'inputs','ja_written_as.tsv'),'w',encoding='utf-8',newline='') as fh:
    w=csv.writer(fh,delimiter='\t',lineterminator='\n',quoting=csv.QUOTE_NONE,quotechar=None,escapechar=None); w.writerow(['written','read_as','before','after','english','counts_as','joins']); w.writerows(rows)
print(len(rows))
