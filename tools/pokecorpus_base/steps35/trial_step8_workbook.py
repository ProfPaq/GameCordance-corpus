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
FIX = {'可愛い': 'kawaii', '偶に': 'tama ni', '未だ未だ': 'mada mada', '怒る': 'okoru', '角': 'tsuno', '触る': 'sawaru', '行成': 'ikinari', '止める': 'tomeru, yameru', '良い': 'yoi, ii', '伯父': 'oji', '近付く': 'chikazuku', '信ずる': 'shinzuru, shinjiru'}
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
READ = {('en', 'テレビ', 'telly'): 'Wording', ('en', '島', 'isle'): 'Place name, spreads to ordinary lines', ('fr', '弱い', 'sensible'): 'One set of lines (type match-ups)', ('en', '強い', 'tough'): 'Wording', ('fr', '敵', 'adversaire'): 'Wording', ('en', '敵', 'opponent'): 'Wording', ('fr', '洞窟', 'caverne'): 'Wording', ('en', '洞窟', 'cavern'): 'Place name (Verdant Cavern)', ('fr', '森', 'bois'): 'Place name (Bois aux Chênes)', ('de', '島', 'eiland'): 'Place name (Eiland Eins …)', ('de', '尻尾', 'schwanz'): 'Wording', ('en', '玉', 'sphere'): 'Other thing (Underground spheres)', ('de', '木', 'strauch'): 'Wording (the tree you cut)', ('en', '種類', 'species'): 'Wording', ('de', '育てる', 'aufziehen'): 'Wording', ('en', '話し掛ける', 'speak'): 'Wording', ('fr', '赤い', 'pourpre'): 'Name of a film', ('en', '鍛える', 'toughen'): 'Wording', ('en', '隠れる', 'conceal'): 'One speaker (the Trick Master)', ('fr', '爺', 'papé'): 'Wording', ('fr', '爺', 'papy'): 'Wording', ('de', 'チャンピオン', 'champion'): 'Wording', ('fr', 'チャンピオン', 'champion'): 'Wording', ('en', 'チャンピオン', 'champ'): 'Fixed phrase (Champ-to-be)', ('en', '伯父', 'looker'): 'Name of a person', ('en', '宜しい', 'correct'): 'Fixed phrase', ('de', '書く', 'speichern'): 'Fixed phrase (saving the game)', ('en', '番', 'province'): 'Place name', ('fr', '古代', 'passé'): 'Other sense (Paradox Pokémon)', ('fr', '上がる', 'renforcer'): 'Fixed phrase (item descriptions)', ('en', '若い', 'feller'): 'One speaker', ('en', '早速', 'waste'): 'Fixed phrase', ('en', '未来', 'champ'): 'Fixed phrase (Champ in making)', ('de', 'タイプ', 'elementklasse'): 'Wording', ('en', '隠す', 'stash'): 'One set of lines', ('de', '化石', 'schatz'): 'Fixed phrase (Underground)', ('en', 'ボタン', 'penny'): 'Name of a person', ('en', 'パソコン', 'computer'): 'Wording'}
T3 = []; used = set()
for r in csv.DictReader(open(S + 'trial_step8_games.tsv', encoding='utf-8'), delimiter='\t'):
    k = (r['language'], r['ja_word'], r['translation']); us = r['messages'].split(); us = [us[0]] + ([us[len(us) // 2]] if len(us) > 1 else []); used |= {k} & set(READ)
    T3.append([LN[r['language']], r['ja_word'], rom(r['ja_word']), re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', r['member']), nm(r['translation']), int(r['lines_there']), int(r['ja_lines_there']), None, float(r['share_elsewhere']), nm(r['usual_translation']), float(r['usual_share_elsewhere']), READ.get(k, ''), *(pair(r['language'], us) + ['', ''])[:4]])
print('read notes without row', set(READ) - used)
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
 'Sheet "Not shared": one row per word and language where no single translation is shared, with the cause and example lines.',
 'Sheet "One game differs": a game family gives the word a translation the others rarely use (at least 5 lines, a quarter of its lines there, three times the share elsewhere).',
 'Column "Read": filled in where Claude has read example lines. An empty cell means the row is unread; it may be a name, a fixed phrase or a wrong link.')], [120])
sheet('Shared words', ['Japanese', 'Romaji', 'Languages sharing it', 'English', 'English translations', 'French', 'French translations', 'German', 'German translations'], T1, [14, 16, 11, 14, 40, 14, 40, 14, 40])
sheet('Not shared', ['Language', 'Japanese', 'Romaji', 'Result', 'Cause', 'Translations', 'Translation 1', 'Japanese line 1', 'Translated line 1', 'Translation 2', 'Japanese line 2', 'Translated line 2'], T2, [10, 12, 14, 15, 34, 40, 14, 42, 48, 14, 42, 48])
ws = sheet('One game differs', ['Language', 'Japanese', 'Romaji', 'Games', 'Translation there', 'Lines there', 'Japanese lines there', 'Share there', 'Share elsewhere', 'Usual translation', 'Usual share elsewhere', 'Read', 'Japanese line 1', 'Translated line 1', 'Japanese line 2', 'Translated line 2'], T3, [10, 12, 14, 18, 16, 8, 10, 8, 10, 14, 10, 28, 42, 48, 42, 48])
for i in range(2, ws.max_row + 1):
    ws[f'H{i}'] = f'=F{i}/G{i}'
    for c in 'HIK': ws[f'{c}{i}'].number_format = '0%'
wb.save(os.path.join(sys.argv[1], 'Shared words across languages.xlsx'))
print(collections.Counter(r[2] for r in T1), len(T2), len(T3)); print(collections.Counter((r[0], r[4].split(':')[0]) for r in T2)); print(collections.Counter(r[11].split(' (')[0].split(',')[0] for r in T3))
