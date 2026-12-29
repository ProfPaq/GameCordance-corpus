"""Workbook of the step 8 trial (12-29), after trial_step8.py and trial_step8_games.py. Usage: trial_step8_workbook.py <output folder>. Not part of the method."""
import os, sys, csv, gzip, glob, pickle, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import pykakasi, runs as R
C = R.C; S = C.p('steps35') + '/'; D = pickle.load(open(S + 'trial_step8.pkl', 'rb')); TL = ('en', 'fr', 'de'); LN = dict(en='English', fr='French', de='German')
X = {L: R.Lang(L) for L in TL}; TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)): TX[q[0]] = q[4]
kk = pykakasi.kakasi()
FIX = {'金': 'kane', '得': 'toku', '回': 'kai', '円': 'en', '可愛い': 'kawaii', '偶に': 'tama ni', '未だ未だ': 'mada mada', '怒る': 'okoru', '角': 'tsuno', '触る': 'sawaru', '行成': 'ikinari', '止める': 'tomeru, yameru', '良い': 'yoi, ii', '伯父': 'oji', '近付く': 'chikazuku', '信ずる': 'shinzuru, shinjiru'}
rom = lambda w: FIX.get(w) or ''.join(x['hepburn'] for x in kk.convert(w))
KC = dict(NO='の ', WO='を ', WA='は ', NI='に ', GA='が ', TTE='って', TA='た', TO='と ', DE='で ', MO='も ', DA='だ', KA='か')
def clean(t):
    t = re.sub(r'\{([^|{}]*)\|[^{}]*\}', r'\1', t or ''); t = re.sub(r'<([^<>:]+):[^<>]*>', r'\1', t)
    t = re.sub(r'<([A-Z]+)>', lambda m: KC.get(m[1], ' '), t).replace('#MON', 'POKéMON').replace('#', 'POKé')
    t = re.sub(r'\{text_start\}|<[^>]*>|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]', ' ', t)
    return re.sub(r'\s+', ' ', re.sub(r'(?<=[a-zà-ÿ])-\s+(?=[a-zà-ÿ])', '-', t)).strip()[:600]
ja = lambda u: clean(TX[u].get('ja') or TX[u].get('ja-Hrkt'))
def pair(L, us): return ' '.join('')if not us else [v for u in us for v in (ja(u), clean(TX[u].get(L)))]
def total(L, w):
    t = collections.Counter(); n = 0
    for c in D['ren'][L].get(w, {}).values():
        for k, q in c.items():
            if k == '#': n += q
            else: t[k] += q
    return n, t.pop('–', 0), t
nm = lambda t: re.sub(r'〈.*?〉', '', t).split('/')[0]
def renders(L, w, k=6):
    n, u, t = total(L, w); return ', '.join(f'{nm(x)} {q / n:.0%}' for x, q in t.most_common(40) if X[L].content(x) and q / n >= .02 or q / n >= .2)
W = sorted({w for L, w in D['res']}, key=rom); T1 = []; T2 = []
LAB = {'same': 'shared', 'together': 'shared if joined', 'differs': 'not shared', 'rare': 'too rare to judge', 'none': 'no single translation'}
for w in W:
    row = [w, rom(w)]; good = 0
    for L in TL:
        k, ts, r = D['res'][L, w]; good += k in ('same', 'together'); row += [LAB[k], renders(L, w)]
        if k == 'same': continue
        n, u, t = total(L, w); g = [(x, q / n) for x, q in t.most_common(1)]
        if k == 'none': cause = ('A grammatical word stands for it: ' + nm(g[0][0])) if g and not X[L].content(g[0][0]) and g[0][1] >= .2 else ('Often left out of the translation' if u / n >= .4 else 'Spread over many translations')
        elif k == 'together': cause = 'One meaning over several words: ' + ' + '.join(map(nm, ts))
        elif k == 'rare': cause = 'Too rare to judge: ' + ' + '.join(map(nm, ts))
        elif r[1]: cause = 'Clearly lower in: ' + ', '.join(r[1])
        else: cause = 'No game clearly lower, but absent somewhere or scarce in most games'
        top = [x for x, q in t.most_common(30) if X[L].content(x)][:2]; ex = []
        for x in top:
            us = [u_ for m in D['ren'][L].get(w, {}) for u_, z in D['ex'][L].get((w, m), []) if x in z and 15 < len(ja(u_)) < 110]
            ex += [nm(x), *(pair(L, us[len(us) // 2:len(us) // 2 + 1]) if us else ('', ''))]
        T2.append([LN[L], w, rom(w), LAB[k], cause, renders(L, w), *(ex + [''] * 6)[:6]])
    T1.append(row[:2] + [good + 1] + row[2:])
READ = {(r['language'], r['ja_word'], r['member'], r['translation']): (r['cause'], r['note']) for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trial_step8_read.tsv'), encoding='utf-8'), delimiter='\t')}
T3 = []; used = set()
for r in csv.DictReader(open(S + 'trial_step8_games.tsv', encoding='utf-8'), delimiter='\t'):
    k = (r['language'], r['ja_word'], r['member'], r['translation']); us = r['messages'].split(); us = [us[0]] + ([us[len(us) // 2]] if len(us) > 1 else []); used |= {k} & set(READ)
    T3.append([LN[r['language']], r['ja_word'], rom(r['ja_word']), re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', r['member']), nm(r['translation']), int(r['lines_there']), int(r['ja_lines_there']), None, float(r['share_elsewhere']), nm(r['usual_translation']), float(r['usual_share_elsewhere']), *READ.get(k, ('', '')), *(pair(r['language'], us) + ['', ''])[:4]])
print('read notes without row', set(READ) - used)
# groups: the wording choices under their Japanese word, with the usual translation (trial_step8_partners.tsv) and what each game family uses
HD = os.path.dirname(os.path.abspath(__file__)); CH = collections.defaultdict(lambda: collections.defaultdict(list)); G4 = []; REC = []
for (L, w, m, t), (c, n) in READ.items():
    if c == 'Wording': CH[w, L][t].append(m)
PA = {(r['ja_word'], r['language']): r['usual'].split() for r in csv.DictReader(open(HD + '/trial_step8_partners.tsv', encoding='utf-8'), delimiter='\t')}
assert set(PA) == set(CH), set(PA) ^ set(CH)
MEM = ['RedBlue', 'GoldSilver', 'RubySapphire', 'FireRedLeafGreen', 'DiamondPearl', 'HeartGoldSoulSilver', 'BlackWhite', 'Black2White2', 'XY', 'OmegaRubyAlphaSapphire', 'SunMoon', 'LetsGoPikachuLetsGoEevee', 'SwordShield', 'ScarletViolet']
sp = lambda m: re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', m).replace('Lets Go Pikachu Lets Go Eevee', "Let's Go")
for (w, L) in sorted(CH, key=lambda k: (rom(k[0]), k[1])):
    ts = PA[w, L] + [t for t in CH[w, L] if t not in PA[w, L]]; R_ = D['ren'][L][w]
    for t in ts:
        for m in MEM:
            us = [u for u, z in D['ex'][L].get((w, m), []) if t in z]
            if us: REC.append([w, rom(w), L, t, m, len(us), R_[m]['#'], ' '.join(us)])
    G4.append([w, rom(w), LN[L], ', '.join(map(nm, PA[w, L])), '; '.join(f"{nm(t)} ({', '.join(map(sp, ms))})" for t, ms in CH[w, L].items()), *[(', '.join(f'{nm(t)} {R_[m][t]}' for t in sorted(ts, key=lambda t: -R_[m].get(t, 0)) if R_[m].get(t)) or '–') + f" (of {R_[m]['#']})" if m in R_ else '' for m in MEM]])
with open(S + 'trial_step8_groups.tsv', 'w', encoding='utf-8', newline='') as fh:
    q = csv.writer(fh, delimiter='\t', lineterminator='\n'); q.writerow('ja_word romaji language translation member lines ja_lines messages'.split()); q.writerows(REC)
print('groups', len(G4), 'words', len({r[0] for r in G4}), 'records', len(REC))
F = Font(name='Arial', size=10); H = Font(name='Arial', size=10, bold=True, color='FFFFFF'); FI = PatternFill('solid', fgColor='3B4A6B'); wb = Workbook(); wb.remove(wb.active)
def sheet(name, head, rows, wid, pct=()):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, a in enumerate(wid): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = a
    for q in ws.iter_rows():
        for c in q: c.font = F; c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in ws[1]: c.font = H; c.fill = FI
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions; return ws
ws = sheet('How to read', ['Step 8 trial: the shared words of the franchise compared across four languages'], [[t] for t in (
 'Starting point: the Japanese words that every main-series game uses at a comparable rate and that are key.',
 'A word is "shared" in a translation when one of its translations passes the same test in that language.',
 'Percentages: the share of the Japanese lines with the word in which that translation stands for it. A line can count for several translations.',
 'Sheet "Shared words": one row per Japanese word, with its result and translations in English, French and German.',
 'Sheet "Wording groups": the translations that count as one meaning under a Japanese word. Per game family: the number of lines with each translation, and in brackets all lines with the Japanese word. A translation belongs to the group only where it translates that Japanese word.',
 'Sheet "Drift": pairs of a Japanese word and its translation where one stands out in Pokémon and the other does not, and the text itself differs. Pairs explained by everyday language alone are left out. The verdict of step 9 is given by Claude from the translations of each word; CLICS is a database of meanings that languages express with one word.',
 'Sheet "Not shared": one row per word and language where no single translation is shared, with the cause and example lines.',
 'Sheet "One game differs": a game family gives the word a translation the others rarely use (at least 5 lines, a quarter of its lines there, three times the share elsewhere).',
 'Column "Cause": given by Claude after reading example lines of every row. "Wording" means the translators chose another word for the same thing; the other causes are not a choice of wording.')], [120])
sheet('Shared words', ['Japanese', 'Romaji', 'Languages sharing it', 'English', 'English translations', 'French', 'French translations', 'German', 'German translations'], T1, [14, 16, 11, 14, 40, 14, 40, 14, 40])
sheet('Wording groups', ['Japanese', 'Romaji', 'Language', 'Usual translations', 'Wording choice (games)', *map(sp, MEM)], G4, [12, 16, 10, 24, 34] + [18] * 14)
DR = pickle.load(open(S + 'trial_drift.pkl', 'rb'))['rows']; KN = {'lumped': 'The translation also stands for other Japanese words', 'split': 'The Japanese word has several translations', 'text': 'Used more on one side', 'counting': 'Difference in which lines are counted'}
RN = {'K1': 'everyday language', 'K2': 'other franchises'}
T5 = [[LN[r[1]], *((r[3], rom(r[3]), ' + '.join(map(nm, r[4]))) if r[0] == 'from ja' else (' + '.join(r[4]), ' + '.join(map(rom, r[4])), nm(r[3]))), RN[r[2]], 'Japanese' if (r[5] == 'original side') else LN[r[1]], *((r[8], r[9], round(2 ** r[6], 1), round(2 ** r[7], 1)) if r[0] == 'from ja' else (r[9], r[8], round(2 ** r[7], 1), round(2 ** r[6], 1))), KN[r[-1]]] for r in DR if r[-1] != 'reference']
V9 = {(r['language'], r['ja_word'], r['translation']): (r['verdict'], r['note']) for r in csv.DictReader(open(HD + '/trial_step9.tsv', encoding='utf-8'), delimiter='\t')}
T5 = [t + list(V9.get((r[1], *((r[3], '+'.join(r[4])) if r[0] == 'from ja' else ('+'.join(r[4]), r[3]))), ('Counting', 'The two languages do not have the same lines counted'))) for t, r in zip(T5, [r for r in DR if r[-1] != 'reference'])]
T5.sort(key=lambda r: (r[11], r[0], r[2]))
sheet('Drift', ['Language', 'Japanese', 'Romaji', 'Translation', 'Compared with', 'Stands out in', 'Japanese uses', 'Translation uses', 'Japanese: times more frequent', 'Translation: times more frequent', 'Cause', 'Step 9: verdict', 'Step 9: note'], T5, [10, 14, 16, 22, 16, 12, 10, 10, 12, 12, 36, 24, 70])
sheet('Not shared', ['Language', 'Japanese', 'Romaji', 'Result', 'Cause', 'Translations', 'Translation 1', 'Japanese line 1', 'Translated line 1', 'Translation 2', 'Japanese line 2', 'Translated line 2'], T2, [10, 12, 14, 15, 34, 40, 14, 42, 48, 14, 42, 48])
ws = sheet('One game differs', ['Language', 'Japanese', 'Romaji', 'Games', 'Translation there', 'Lines there', 'Japanese lines there', 'Share there', 'Share elsewhere', 'Usual translation', 'Usual share elsewhere', 'Cause', 'Note', 'Japanese line 1', 'Translated line 1', 'Japanese line 2', 'Translated line 2'], T3, [10, 12, 14, 18, 16, 8, 10, 8, 10, 14, 10, 26, 26, 42, 48, 42, 48])
for i in range(2, ws.max_row + 1):
    ws[f'H{i}'] = f'=F{i}/G{i}'
    for c in 'HIK': ws[f'{c}{i}'].number_format = '0%'
wb.save(os.path.join(sys.argv[1], 'Shared words across languages.xlsx'))
print(collections.Counter(r[2] for r in T1), len(T2), len(T3)); print(collections.Counter((r[0], r[4].split(':')[0]) for r in T2)); print(collections.Counter(r[11] for r in T3))
