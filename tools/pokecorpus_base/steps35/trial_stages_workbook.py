"""Workbook of the trial on the number of stages (12-30). Usage: trial_stages_workbook.py <output folder>. Reads what trial_stages.py, trial_stages_checks.py and
trial_stages_meanings.py wrote. The glosses are Claude's."""
import os, sys, csv, json, gzip, glob, pickle, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import runs as R, stages as ST
C = R.C; T = ST.TAGS(); LN = dict(ja='Japanese', en='English', fr='French', de='German'); D = C.p('stages')
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))
J = '''飛行 hikou flight;進化 shinka evolution;能力 nouryoku ability;伝説 densetsu legend;姿 sugata form, figure;獲物 emono prey;叩きのめす tatakinomesu beat down;雑誌 zasshi magazine;記す shirusu write down, record;穏やか odayaka calm, gentle;毒液 dokueki venom;オカルト okaruto occult;アローラ Aroora Alola;食べる taberu eat;直ぐ sugu at once;焼く yaku burn;擦り合わせる suriawaseru rub together;尽くす tsukusu do to the very end;似る niru resemble;目撃 mokugeki sighting;理解 rikai understanding;気持ち kimochi feeling;捕らえる toraeru catch;悪い warui bad;心 kokoro heart, mind;小さい chiisai small;地方 chihou region;呼ぶ yobu call;取り戻す torimodosu get back;代わり kawari in place of;ライバル raibaru rival;アップ appu up (goes up);頭 atama head;電撃 dengeki electric shock;謎 nazo mystery;苦手 nigate weak point, poor at;絶滅 zetsumetsu extinction;砕く kudaku smash;目玉 medama eyeball;発射 hassha firing;生物 seibutsu living thing;激しい hageshii fierce;探検 tanken expedition;巻き起こす makiokosu stir up;巨大 kyodai huge;小さな chiisana small;大地 daichi earth, land;周囲 shuui surroundings;力 chikara strength;仕留める shitomeru bring down (prey);人間 ningen human;争い arasoi conflict;下手 heta clumsy;エネルギー enerugii energy;強敵 kyouteki strong enemy;知能 chinou intelligence;戦い tatakai battle, fight;海 umi sea;寝る neru sleep;ガラル Gararu Galar;化石 kaseki fossil;腕 ude arm;ヒスイ Hisui Hisui;相手 aite opponent;電気 denki electricity;魚 sakana fish;世界 sekai world;引き裂く hikisaku tear apart;大きな ookina big;空 sora sky;鼻 hana nose;葉っぱ happa leaf;毒 doku poison;神話 shinwa myth;育つ sodatsu grow up;生まれる umareru be born;拳 kobushi fist;現われる arawareru appear;強靭 kyoujin tough;餌 esa animal food'''
MAC = lambda r: re.sub('gii$', 'gī', r.replace('ou', 'ō').replace('oo', 'ō').replace('uu', 'ū'))
JG = {x.split(' ', 2)[0]: (MAC(x.split(' ', 2)[1]), x.split(' ', 2)[2]) for x in J.split(';')}
FG = dict(x.split('=') for x in '''combat=fight;puissance=power;apparence=appearance;proie=prey;calme=calm;agir=act (s'agir de: be);revue=magazine;paranormal=paranormal;légendaire=legendary;gens=people;fatiguer=tire;raconter=tell;phénomène=phenomenon;petit=small;mer=sea;ciel=sky;alola=Alola;évoquer=evoke;évoluer=evolve;souvent=often;principalement=mainly;poisson=fish;plume=feather;partir=leave;mystérieux=mysterious;langage=language;exploration=exploration;adversaire=opponent;abri=shelter;toxique=toxic;tirer=pull, shoot;récit=account;repousser=push back;puissant=powerful;profiter=take advantage;poison=poison;poing=fist;plage=beach;nez=nose;météorite=meteorite;légende=legend;grandir=grow;enflammer=set on fire;découper=cut up;créature=creature;capable=able;bras=arm;aimer=like, love'''.split(';'))
DG = dict(x.split('=') for x in '''jagen=hunt;verbrennen=burn;ergreifen=seize;gewiss=certain;hieb=blow, slash;spucken=spit;wachsen=grow;welt=world;gebiet=area;rivale=rival;legendär=legendary;zeitschrift=magazine;giftig=poisonous;gesund=healthy;flüssigkeit=liquid;entwickeln=develop, evolve;beute=prey;alola=Alola;sprache=language;gewaltig=enormous;futter=animal food;arm=arm;zerreißen=tear apart;unheimlich=eerie;speichern=store;schmutzig=dirty;schießen=shoot;region=region;macht=power;legende=legend;klein=small;hervor=forth;hart=hard;form=form;feder=feather;entwicklung=development, evolution;brutal=brutal'''.split(';'))
CAP = {'de': set('welt gebiet rivale zeitschrift flüssigkeit beute alola sprache futter arm region macht legende form feder entwicklung blatt fisch-pokémon kraft herz kampf lebewesen mensch hisui meer galar intelligenz gift gegner energie kopf'.split()), 'fr': {'alola', 'hisui', 'galar'}, 'en': {'alola', 'hisui', 'galar', 'hisuian', 'galarian'}}
show = lambda L, w: w[0].upper() + w[1:] if w in CAP.get(L, ()) else w
def plain(L, t):  # 'alola 7/34 (3e-05)' -> 'Alola 7 and 34 (0.00003)'
    return '; '.join(f'{show(L, a)} {b} and {c} ({float(d):.5f})' for a, b, c, d in re.findall(r'(\S+) (\d+)/(\d+) \(([^)]+)\)', t or ''))
rom = lambda L, w: JG[w][0] if L == 'ja' else ''; glo = lambda L, w: JG[w][1] if L == 'ja' else FG[w] if L == 'fr' else DG[w] if L == 'de' else ''
W = {}
for L in LN: W[L] = [(x[0], x[3], str(int(x[4].split('-')[1])), set(x[6])) for x in pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))['recs'] if x[2] == 'dex' and x[4] and x[4].startswith('dex-')]
FIRST = {l: ST.NAME[sorted(m, key=lambda i: (ST.depth(i), int(i)))[0]] for l, m in ST.MEMB.items()}
def inside(i, u, pool, des): return i in ST.POOL[pool] and not (des == 'first' and ST.depth(i) != 1 or des == 'last' and ST.depth(i) != ST.STAGES[u])
def lines(L, ws, pool, des, only=None):
    n = collections.defaultdict(set); a = collections.defaultdict(set)
    for uid, u, i, w in W[L]:
        if inside(i, u, pool, des) and (not only or ST.STAGES[u] in only):
            a[ST.STAGES[u]].add(u)
            if ws & w: n[ST.STAGES[u]].add(u)
    return n, a
PN = {'all': 'all Pokémon', 'set aside': 'without the Pokémon set aside', 'ordinary': 'also without Legendary, Mythical, Ultra Beasts'}; DN = {'line': 'the whole line', 'first': 'its first Pokémon only', 'last': 'its last Pokémon only'}; GN = {v: k for k, v in ST.LAB.items()}
def key_rows(sub, designs):
    out = []
    for L in LN:
        for r in rd(os.path.join(D, sub, f'groupings43_{L}.tsv')):
            cmp_, pool = r['characteristic'].rsplit(', ', 1); des = next((x for x in ('first', 'last') if x in cmp_), 'line'); only = tuple(int(x) for x in cmp_[:3].split('v')) if 'v' in cmp_[:3] else None
            g = GN[r['group']]; n, a = lines(L, {r['word']}, pool, des, only); rest = [x for x in a if x != g]; assert len(n[g]) == int(r['units_of_group']), r
            o = sum(len(n[x]) for x in rest); ref = 'all other lines' if not only else f'lines of {ST.LAB[rest[0]]}'
            out.append([PN[pool], DN[des], r['group'], ref, LN[L], show(L, r['word']), rom(L, r['word']), glo(L, r['word']), len(n[g]), len(a[g]), None, o, sum(len(a[x]) for x in rest), None, float(r['chance']), ', '.join(sorted(FIRST[u] for u in n[g])[:40])])
    q = {v: i for i, v in enumerate(PN.values())}; z = {v: i for i, v in enumerate(DN.values())}
    return sorted(out, key=lambda r: (-q[r[0]], z[r[1]], r[3] != 'all other lines', r[3], GN[r[2]], list(LN.values()).index(r[4]), r[14]))
S1 = key_rows('', None); S2 = key_rows('single', None)
CK = json.load(open(os.path.join(D, 'checks.json'), encoding='utf-8'))
PN2 = {**PN, 'no first partners': 'also without the 27 lines of first partner Pokémon'}
S3 = [[PN2[p], DN[d], LN[L], g, n, k, l, c] for L, p, d, g, n, t, k, l, c in CK['luck']]; S3.sort(key=lambda r: (-list(PN2.values()).index(r[0]), list(DN.values()).index(r[1])))
S4 = [[DN[d], LN[L], n, k, m, a, b] for L, d, n, k, m, a, b, _ in CK['others']]
S5 = []
for r in csv.reader(open(os.path.join(D, 'tendencies.tsv'), encoding='utf-8'), delimiter='\t'):
    if r[0] == 'pool': continue
    S5.append([PN[r[0]], DN[r[1]], r[2], r[3], r[4], *JG[r[4]], int(r[5]), int(r[6]), None, int(r[7]), int(r[8]), None, float(r[10]), plain('en', r[12]), plain('fr', r[13]), plain('de', r[14])])
S5b = [[PN[p], DN[d], n, a, b, c, x, y, z] for p, d, n, a, b, c, x, y, z in CK['tendencies']]
S6 = []
for r in csv.reader(open(os.path.join(D, 'meanings.tsv'), encoding='utf-8'), delimiter='\t'):
    if r[0] == 'meaning': continue
    S6.append([r[0], DN[r[1]], LN[r[3]], int(r[5]), int(r[6]), None, int(r[7]), int(r[8]), None, int(r[9]), int(r[10]), None, r[2]] + [float(x) for x in r[11:]] + [r[4]])
TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)):
        if q[0] in T: TX[q[0]] = q[4]
KC = dict(NO='の ', WO='を ', WA='は ', NI='に ', GA='が ', TTE='って', TA='た', TO='と ', DE='で ', MO='も ', DA='だ', KA='か')
def clean(t):
    t = re.sub(r'\{text_start\}', '', t or ''); t = re.sub(r'\{([^|{}]*)\|[^{}]*\}', r'\1', t); t = re.sub(r'<([A-Z]+)>', lambda m: KC.get(m[1], ' '), t).replace('#MON', 'POKéMON').replace('#', 'POKé')
    return re.sub(r'\s+', ' ', re.sub(r'(?<=[a-zà-ÿ])-\s+(?=[a-zà-ÿ])', '-', re.sub(r'<[^>]*>|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]', ' ', t))).strip()
JA = lambda u: clean(TX[u].get('ja') or TX[u].get('ja-Hrkt')); EN = lambda u: clean(TX[u].get('en'))
GO = {g: i for i, g in enumerate(('RedBlue Yellow Stadium GoldSilver Crystal Stadium2 RubySapphire FireRedLeafGreen Emerald DiamondPearl Platinum HeartGoldSoulSilver Ranch BlackWhite Black2White2 XY OmegaRubyAlphaSapphire SunMoon UltraSunUltraMoon LetsGoPikachuLetsGoEevee SwordShield BrilliantDiamondShiningPearl LegendsArceus ScarletViolet LegendsZA Sleep TCGPocket Pokopia Champions HOME Bank').split())}
order = lambda u: (GO.get(T[u]['game'], 99), u)
S7 = []; seen = set()
for r in sorted(rd(os.path.join(D, 'evolving.tsv')), key=lambda r: (r['stages_of_line'], r['position'], int(r['national_number']), order(r['message']))):
    k = (r['species'], re.sub(r'\W', '', EN(r['message']) or JA(r['message'])).lower())
    if k in seen: continue
    seen.add(k); S7.append([ST.LAB[int(r['stages_of_line'])], int(r['position']), r['species'], r['waits_or_prepares'], r['ordinary'], r['message'], JA(r['message']), EN(r['message'])])
# the entries behind the words of the small differences and the key words of ordinary Pokémon (Japanese)
S8 = []; todo = []
for r in S5:
    if r[0] == PN['ordinary'] and r[3] == 'more': todo.append((r[4], GN[r[2]], next(k for k, v in DN.items() if v == r[1])))
for r in S1:
    if r[0] == PN['ordinary'] and r[4] == 'Japanese' and r[3] == 'all other lines': todo.append((r[5], GN[r[2]], 'line'))
for w, g, des in dict.fromkeys(todo):
    seen = set()
    for uid, u, i, ws in sorted(W['ja'], key=lambda x: (int(x[2]), order(x[0]))):
        if w in ws and ST.STAGES[u] == g and inside(i, u, 'ordinary', des):
            k = (i, re.sub(r'\W', '', EN(uid) or JA(uid)).lower())
            if k in seen: continue
            seen.add(k); S8.append([w, *JG[w], ST.LAB[g], DN[des], ST.NAME[i], uid, JA(uid), EN(uid)])
def st(i): r = next(r for r in T.values() if r['national_number'] == i); return r['gender'] if r['gender'] not in ('Gender known', 'Gender unknown') else ''
STAT = {}
for r in T.values(): STAT.setdefault(r['national_number'], r['gender'] if r['gender'] not in ('Gender known', 'Gender unknown') else '')
aside = {ST.LINE[i] for i in ST.ASIDE}; S9 = []
for l, m in sorted(ST.MEMB.items(), key=lambda x: min(map(int, x[1]))):
    p = sorted({ST.path(i, f) for i in m for f in (False, True)}); mem = '; '.join(f"stage {d}: " + ', '.join(ST.NAME[i] for i in sorted(m, key=int) if ST.depth(i) == d) for d in range(1, ST.STAGES[l] + 1))
    S9.append([mem, ST.STAGES[l], ST.NOBABY[l], '' if p == [ST.STAGES[l]] else ' / '.join(map(str, p)), ' / '.join(sorted({STAT[i] for i in m if STAT[i]})), 'yes' if l in aside else '', min(ST.GEN[i] for i in m), max(ST.GEN[i] for i in m)])
assert len(S9) == 540
wb = Workbook(); wb.remove(wb.active); F = Font(name='Arial', size=10); HF = Font(name='Arial', size=10, bold=True, color='FFFFFF'); FI = PatternFill('solid', fgColor='3B4A6B')
def sheet(name, head, rows, wid, pct=(), sci=(), dec=()):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, a in enumerate(wid): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = a
    for c, a, b in pct:
        for i in range(2, ws.max_row + 1): ws[f'{c}{i}'] = f'=IF({b}{i}=0,0,{a}{i}/{b}{i})'; ws[f'{c}{i}'].number_format = '0%'
    for q in ws.iter_rows():
        for c in q: c.font = F; c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in sci:
        for i in range(2, ws.max_row + 1): ws[f'{c}{i}'].number_format = '0.00000'
    for c in dec:
        for i in range(2, ws.max_row + 1): ws[f'{c}{i}'].number_format = '0.00'
    for c in ws[1]: c.font = HF; c.fill = FI
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions; return ws
sheet('How to read', ['Pokédex entries of evolution lines with one, two and three stages'], [[t] for t in (
 'Counting. A line has as many stages as its longest path from the first Pokémon to the last. A baby Pokémon is a stage (Pichu, Pikachu, Raichu: three). A branched line counts once, by its longest branch (Eevee: two). A line that is longer in one region has the longer length (Farfetch’d, Sirfetch’d: two). A line has its present length in every game. Sheet "Lines" lists all 540 lines and what another way of counting would give.',
 'Every figure is a number of evolution lines whose entries have the word, not a number of uses.',
 'Which Pokémon: all; without the Pokémon you set aside (Paradox Pokémon, the lines of Cosmog, Poipole and Staryu); also without Legendary and Mythical Pokémon and Ultra Beasts.',
 'Sheet "Key words": the words that pass the method’s test: at least 3 lines, at least twice as often as lines with a similar amount of text, chance under 1 in 1,000. "One Pokémon per line" is the same test with every line standing for its first or its last Pokémon only, so that all lines have about as much text.',
 'Sheet "Chance": how many key words the same lists have when the number of stages is dealt out at random (1,000 deals). Share of deals with as many = how often chance does as well. The first rows leave out the 27 lines of first partner Pokémon as well, which all have three stages: over the whole lines 5 words pass there, against 11 with them.',
 'Sheet "Other traits": the same test on the same Pokémon, split by type, Egg Group, colour, shape and generation.',
 'Sheets "Small differences" and "Small differences, chance": words that a group uses more or less than chance gives once in 100, in Japanese and in at least two translations. The translations tell the same entries, so their agreement is no evidence against chance; the chance sheet makes the same count on 1,000 random deals.',
 'Sheet "Meanings": several words of one meaning counted together, with the difference tested again among lines of similar height, base stats, type and generation, and without the first partner Pokémon and the lines that end at a base stat total of 600. Claude drew up the word lists after seeing the key words, so these counts describe and do not test.',
 'Sheet "Entries on evolving": every entry with 進化 (shinka) or "evolve", "evolution"; Mega Evolution counts as a word of its own and is not included (eight ordinary one-stage lines mention it). The column "Waits or prepares" is Claude’s reading. No Pokédex entry names a last stage, a number of stages or a limit; Claude searched for 最終, 究極, 完全体, これ以上, 段階, 回, final, ultimate, stage, twice, cannot evolve, fully grown and the like.',
 'Sheet "Entries": the entries behind the Japanese words of the ordinary Pokémon that a group uses more. The same English text of a Pokémon is given once.',
 'Counted on 31 December 2026. This file replaces the one of 30 December.')], [150])
KH = ['Which Pokémon', 'A line stands for', 'More often in lines of', 'Compared with', 'Language', 'Word', 'Romaji', 'Meaning', 'Lines with the word', 'of', 'Share', 'Other lines with the word', 'of', 'Share', 'Chance', 'Lines (first Pokémon)']; KW = [24, 18, 14, 18, 10, 16, 14, 18, 9, 6, 7, 10, 6, 7, 10, 90]
sheet('Key words', KH, S1, KW, pct=(('K', 'I', 'J'), ('N', 'L', 'M')), sci='O'); sheet('One Pokémon per line', KH, S2, KW, pct=(('K', 'I', 'J'), ('N', 'L', 'M')), sci='O')
sheet('Chance', ['Which Pokémon', 'A line stands for', 'Language', 'Lines of', 'Lines', 'Key words', 'By chance', 'Share of deals with as many'], S3, [34, 22, 11, 14, 8, 10, 10, 14], dec='G', sci='H')
sheet('Other traits', ['A line stands for', 'Language', 'Split by', 'Groups of 30 lines or more', 'Key words per group (average)', 'Fewest', 'Most'], S4, [22, 11, 18, 14, 16, 9, 9], dec='E')
sheet('Small differences', ['Which Pokémon', 'A line stands for', 'Lines of', 'Use the word', 'Word', 'Romaji', 'Meaning', 'Lines with the word', 'of', 'Share', 'Other lines with the word', 'of', 'Share', 'Chance', 'English: lines of the group and other lines (chance)', 'French', 'German'], S5, [30, 20, 13, 9, 10, 12, 16, 9, 6, 7, 10, 6, 7, 10, 30, 30, 30], pct=(('J', 'H', 'I'), ('M', 'K', 'L')), sci='N')
sheet('Small differences, chance', ['Which Pokémon', 'A line stands for', 'Lines', 'Words found in Japanese and two or more translations', 'By chance', 'Share of deals with as many', 'Words found in all four languages', 'By chance', 'Share of deals with as many'], S5b, [34, 22, 8, 18, 10, 14, 16, 10, 14], dec=('E', 'H'), sci=('F', 'I'))
MH = ['Meaning', 'A line stands for', 'Language', 'One stage', 'of', 'Share', 'Two stages', 'of', 'Share', 'Three stages', 'of', 'Share', 'Group tested']
for a in ('similar amount of text', 'similar height', 'similar base stats', 'same type', 'similar generation', 'without first partners', 'without first partners and 600s'): MH += [f'Times as often, {a}', 'Chance']
sheet('Meanings', MH + ['Words counted'], S6, [22, 20, 10] + [7] * 9 + [13] + [12, 10] * 7 + [60], pct=(('F', 'D', 'E'), ('I', 'G', 'H'), ('L', 'J', 'K')), dec=('N', 'P', 'R', 'T', 'V', 'X', 'Z'), sci=('O', 'Q', 'S', 'U', 'W', 'Y', 'AA'))
sheet('Entries on evolving', ['Lines of', 'Stage', 'Pokémon', 'Waits or prepares', 'Ordinary Pokémon', 'Message', 'Japanese', 'English'], S7, [13, 7, 14, 10, 10, 34, 60, 80])
sheet('Entries', ['Word', 'Romaji', 'Meaning', 'Lines of', 'A line stands for', 'Pokémon', 'Message', 'Japanese', 'English'], S8, [10, 12, 16, 13, 18, 14, 34, 60, 80])
sheet('Lines', ['Pokémon', 'Stages', 'Stages if a baby is no stage', 'Stages by path (branches and regional forms apart), where different', 'Legendary, Mythical, Ultra Beast, Paradox', 'Has a Pokémon you set aside', 'First generation', 'Latest generation'], S9, [80, 8, 12, 20, 26, 12, 11, 11])
f = os.path.join(sys.argv[1], 'Pokedex words by number of stages.xlsx'); wb.save(f); print(f, {ws.title: ws.max_row - 1 for ws in wb})
