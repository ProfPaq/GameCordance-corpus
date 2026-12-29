"""Trial, 12-29, of step 10 (reading the lines): the material for the words that the step 9 trial marked as a translators' choice.
Per subject: the counts of step 3 in each language, the translations of step 5.1 with their shares, the other Japanese words behind those
translations (near-synonyms the game itself uses), the spellings of the Japanese word, and 20 lines spread over the main-series games.
Usage: trial_step10.py <output folder>. Writes "Step 10 reading.xlsx". The three tests of step 10 are the user's; their columns are left empty.
With $DICT_DIR set, the near-synonyms and senses of trial_step10_dict.py are added. Not done here: the checks of steps 6 and 7. Not part of the method."""
import os, sys, csv, gzip, glob, pickle, re, collections, hashlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import runs as R, shared as H, trial_step10_dict as DI
C = R.C; TL = ('en', 'fr', 'de'); LN = dict(ja='Japanese', en='English', fr='French', de='German'); OUT = C.p('steps35')
X = {L: R.Lang(L) for L in ('ja',) + TL}; S3 = {L: {r['word']: r for r in csv.DictReader(open(os.path.join(OUT, f'step3_{L}.tsv'), encoding='utf-8'), delimiter='\t')} for L in X}
M = pickle.load(gzip.open(os.path.join(OUT, 'mirrors.pkl.gz')))['PAIR']
SUBJ = [('技', 'waza', 'move, technique', 'move is the English term; half the uses of move stand for it'),
        ('特性', 'tokusei', 'characteristic; Ability', 'Ability is the English term'),
        ('能力', 'nouryoku', 'ability, power', 'ordinary word with one game-term sense (stat)'),
        ('レポート', 'repooto', 'report', 'the translations say save where the Japanese says write a report'),
        ('育てる', 'sodateru', 'raise', 'German trainieren and French entraîner (train) beside aufziehen and élever (raise)'),
        ('特殊', 'tokushu', 'special', 'French spécial as a game term'),
        ('得', 'toku', 'gain, bargain', 'German Tipp, on the signs with advice')]
TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)): TX[q[0]] = q[4]
KC = dict(NO='の ', WO='を ', WA='は ', NI='に ', GA='が ', TTE='って', TA='た', TO='と ', DE='で ', MO='も ', DA='だ', KA='か')
def clean(t):
    t = re.sub(r'\{([^|{}]*)\|[^{}]*\}', r'\1', t or ''); t = re.sub(r'<([^<>:]+):[^<>]*>', r'\1', t)
    t = re.sub(r'<([A-Z]+)>', lambda m: KC.get(m[1], ' '), t).replace('#MON', 'POKéMON').replace('#', 'POKé')
    t = re.sub(r'\{text_start\}|<[^>]*>|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]', ' ', t)
    return re.sub(r'\s+', ' ', re.sub(r'(?<=[a-zà-ÿ])-\s+(?=[a-zà-ÿ])', '-', t)).strip()[:500]
ja = lambda u: clean(TX[u].get('ja') or TX[u].get('ja-Hrkt'))
nm = lambda t: re.sub(r'〈.*?〉', '', t).split('/')[0] + (' (' + t.split('/')[1] + ')' if '/' in t else '')
sp = lambda m: re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', m).replace('Lets Go Pikachu Lets Go Eevee', "Let's Go")
STORY = {r[0] for r in pickle.load(gzip.open(C.p('steps35', 'corpus_ja.pkl.gz')))['recs'] if r[2] in R.STORY}
MEM = ['RedBlue', 'GoldSilver', 'RubySapphire', 'FireRedLeafGreen', 'DiamondPearl', 'HeartGoldSoulSilver', 'BlackWhite', 'Black2White2', 'XY', 'OmegaRubyAlphaSapphire', 'SunMoon', 'LetsGoPikachuLetsGoEevee', 'SwordShield', 'ScarletViolet']
want = {s[0] for s in SUBJ}; LINES = collections.defaultdict(lambda: collections.defaultdict(list)); SPELL = collections.defaultdict(collections.Counter); seen = set()
for g in [g for g in C.ORDER if g not in H.OUT_ and os.path.exists(C.p('tok', f'{g}.pkl.gz'))]:
    m = H.FAM.get(g, g); FJ = pickle.load(gzip.open(C.p('forms', 'ja', f'{g}.pkl.gz'))); FD = pickle.load(gzip.open(C.p('forms', 'de', f'{g}.pkl.gz'))); TK = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    for uid, v in FJ.items():
        if uid not in STORY: continue
        t = ja(uid); k = (m, t)
        hit = want.intersection(v[0])
        if hit and k not in seen:
            seen.add(k)
            for w in hit:
                LINES[w][m].append(uid)
                for (s, *_), f in zip(TK[uid]['ja'], v[0]):
                    if f == w: SPELL[w]['in kanji' if re.search(r'[\u4e00-\u9fff]', s) else 'in katakana' if re.search(r'[\u30a1-\u30fa]', s) else 'in hiragana'] += 1
        if uid in FD and 'ohr' in FD[uid][0] and not re.search('耳|みみ|ミミ', t) and ('ohr', m, t) not in seen: seen.add(('ohr', m, t)); LINES['ohr'][m].append(uid)
def pick(w, n=20):
    """n lines spread over the game families: by turns, lines of ordinary length first, in a fixed order"""
    pool = {m: sorted(us, key=lambda u: (not 12 <= len(ja(u)) <= 90, hashlib.md5(u.encode()).hexdigest())) for m, us in LINES[w].items()}; out = []
    while len(out) < n and any(pool.values()):
        for m in MEM:
            if pool.get(m) and len(out) < n: out.append((m, pool[m].pop(0)))
    return sorted(out, key=lambda q: MEM.index(q[0]))
def stand(L, w):
    r = S3[L].get(w)
    if not r: return 'no row'
    f = lambda k: ('yes' if r[k] == 'key' else 'no' if r[k] == 'not' else 'cannot tell') + (f" ({2 ** float(r[k + '_LR']):.1f}×)" if r[k + '_LR'] not in ('', None) and r[k] != 'cannot' else '')
    return f"{r['count']} uses; everyday {LN[L]}: {f('K1')}; other franchises: {f('K2')}; shared by the series: {'yes' if r['L3'] == 'locked' else 'no' if r['L3'] == 'not' else 'cannot tell'}"
F = Font(name='Arial', size=10); HF = Font(name='Arial', size=10, bold=True, color='FFFFFF'); FI = PatternFill('solid', fgColor='3B4A6B'); YE = PatternFill('solid', fgColor='FFFF00'); wb = Workbook(); wb.remove(wb.active)
def sheet(name, head, rows, wid):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, a in enumerate(wid): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = a
    for q in ws.iter_rows():
        for c in q: c.font = F; c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in ws[1]: c.font = HF; c.fill = FI
    ws.freeze_panes = 'A2'; return ws
sheet('How to read', ['Step 10: reading the lines. Material for the words marked as a translators\' choice'], [[t] for t in (
 'Overview: one row per Japanese word, with the counts, its translations, the other Japanese words those translations stand for, its spellings, and what the dictionaries say.',
 'The yellow columns are yours: the three tests of step 10 (is the usage definite, is the word important, is there evidence of a shared meaning) and whether it gets a page. On the sheet Near-synonyms: your check of "Same meaning?".',
 'Near-synonyms: the words of about the same meaning that the sources list and the games use. Not in the games: the listed words that the games do not use. Dictionary senses: the meanings in the dictionary, in short, and what the games have.',
 'Sources: Daijisen is a publisher\'s dictionary (Digital Daijisen, Shogakukan), read on Kotobank on 29 December 2026; its list covers a whole group of words, so not every word fits, and for 育てる (sodateru) the end of the list was cut off in the text read. NINJAL is the word list by meaning of the National Institute for Japanese Language and Linguistics; taken are the words of the same smallest group. WordNet is the Japanese WordNet, made by translating the English one, and the loosest of the three.',
 'Not looked up yet: 使い方の分かる類語例解辞典 and 角川類語新辞典, both in JapanKnowledge.',
 'Uses in the games: in the counted text, repeated lines once. Per million: in the general corpus; empty where that corpus does not have it as a word of its own.',
 '"In the games" and "Same meaning?" are Claude\'s reading of 3 to 5 lines per word, and of 12 to 20 for the words with mixed meanings. Yes: could stand in its place in one of its meanings. Partly: shares a part of the meaning. No: another meaning.',
 'One sheet per word: 20 lines with the word, spread over the main-series games, in four languages. Repeated lines are taken once.',
 'Translations: the share of the places with the Japanese word where that translation stands for it, and in brackets the share of the translation\'s places that stand for this word.',
 '"Stands out": used at least twice as often as in the text compared with. × = times as often.',
 'Sheet Ohr: German lines with Ohr where the Japanese line has no ear.',
 'Not in this material: whether a remake changed the word.',
 'Credits: 国立国語研究所(2004)『分類語彙表増補改訂版データベース』(ver.1.0), CC BY-NC-SA 3.0. Japanese WordNet, NICT 2009-2010, in the Open Multilingual Wordnet 1.4. Readings and English meanings partly from JMdict (EDRDG).')], [130])
OV = []
for w, ro, gl, why in SUBJ:
    row = [w, ro, gl, why, DI.SHORT[w], stand('ja', w), '; '.join(f'{s} {n}' for s, n in SPELL[w].most_common())]; near = collections.Counter()
    for L in TL:
        ts = sorted(((t, f, b, n) for (a, t), (n, f, b, _) in M[L].items() if a == w and X[L].content(t)), key=lambda q: -q[1])[:4]
        row.append('\n'.join(f'{nm(t)} {f:.0%} ({b:.0%}): ' + stand(L, t).split(';', 1)[1].strip() for t, f, b, n in ts) or 'no translation reaches 20 %')
        for t, f, b, n in ts[:2]:
            for (a, t2), (n2, f2, b2, _) in M[L].items():
                if t2 == t and a != w and b2 >= .1 and X['ja'].content(a): near[a] = max(near[a], b2)
    row.append('; '.join(f"{a} ({S3['ja'][a]['count']} uses)" if a in S3['ja'] else a for a, _ in near.most_common(6)))
    OV.append(row + ['', '', '', ''])
ws = sheet('Overview', ['Japanese', 'Romaji', 'Gloss', 'Why it is here', 'What the dictionaries say', 'Japanese: counts', 'Spellings', 'English translations', 'French translations', 'German translations', 'Other Japanese words behind these translations', '1. Usage definite?', '2. Important?', '3. Shared meaning?', 'Page?'], OV, [10, 11, 16, 30, 46, 34, 18, 44, 44, 44, 34, 14, 14, 14, 12])
for r in ws.iter_rows(min_row=2, min_col=12, max_col=15):
    for c in r: c.fill = YE
if DI.D:
    ro6 = {q[0]: q[1] for q in SUBJ}; A, U, miss = DI.tables(S3['ja'], [q[0] for q in SUBJ if q[0] != '能力']); assert not miss, miss
    ws = sheet('Near-synonyms', ['Word', 'Near-synonym', 'Romaji', 'Meaning', 'Listed by', 'Uses in the games', 'Per million, everyday Japanese', 'In the games', 'Same meaning?', 'Note', 'Your check'], [[f'{a[0]} ({ro6[a[0]]})'] + a[1:] + [''] for a in A], [18, 16, 17, 28, 26, 12, 14, 52, 11, 44, 14])
    for r in ws.iter_rows(min_row=2, min_col=11, max_col=11):
        for c in r: c.fill = YE
    ws.auto_filter.ref = ws.dimensions
    ws = sheet('Not in the games', ['Word', 'Near-synonym', 'Romaji', 'Meaning', 'Listed by', 'Note'], [[f'{u[0]} ({ro6[u[0]]})'] + u[1:] for u in U], [18, 20, 24, 44, 26, 52]); ws.auto_filter.ref = ws.dimensions
    sheet('Dictionary senses', ['Word', 'Sense', 'Meaning, in short', 'In', 'In the games', 'Kotobank'], [[f'{q[0]} ({ro6[q[0]]})', *q[1:], DI.LINK[q[0]]] for q in DI.SENSES], [18, 8, 46, 34, 70, 50])
    print(len(A), 'near-synonyms in the games,', len(U), 'not in the games')
for w, ro, gl, why in SUBJ + [('ohr', 'Ohr', '', '')]:
    rows = [[sp(m), u, ja(u), clean(TX[u].get('en')), clean(TX[u].get('fr')), clean(TX[u].get('de'))] for m, u in pick(w)]
    sheet(ro if w != 'ohr' else 'Ohr', ['Games', 'Message', 'Japanese', 'English', 'French', 'German'], rows, [18, 26, 44, 48, 48, 48])
    print(w, sum(map(len, LINES[w].values())), len(rows))
wb.save(os.path.join(sys.argv[1], 'Step 10 reading.xlsx'))
for r in OV: print(r[0], r[6])
