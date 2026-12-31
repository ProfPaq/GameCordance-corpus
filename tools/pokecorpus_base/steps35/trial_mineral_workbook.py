"""Workbook of trial_mineral.py (12-30). Usage: trial_mineral_workbook.py <output folder>. The word lists per meaning are Claude's, made after seeing the key words."""
import os, sys, csv, gzip, glob, pickle, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import pykakasi, runs as R
C = R.C; rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')); LN = dict(ja='Japanese', en='English', fr='French', de='German')
tags = rd(C.p('steps35', 'pokedex_tags.tsv')); info = {r['message']: r for r in tags}; kk = pykakasi.kakasi(); FIX = {'空中': 'kuuchuu', '宇宙': 'uchuu', '何故': 'naze', '科学力': 'kagakuryoku', '移動': 'idou'}
rom = lambda w: FIX.get(w) or ''.join(x['hepburn'] for x in kk.convert(w))
mn = lambda r: 'Mineral' in (r['egg_group_1'], r['egg_group_2'])
def side(r): return 'target' if mn(r) and r['gender'] == 'Gender unknown' else 'gendered' if mn(r) and r['gender'] == 'Gender known' else 'other'
D = {'mystery': dict(ja='謎 不思議 不可思議 ミステリアス', en='mystery mysterious', fr='mystère mystérieux', de='rätselhaft rätsel mysteriös geheimnisvoll'),
     'float': dict(ja='浮かぶ 浮く 空中 宙 浮き上がる 浮かべる 浮遊', en='float levitate hover midair', fr='flotter léviter', de='schweben'),
     'space': dict(ja='宇宙', en='space', fr='espace spatial', de='weltall weltraum all'),
     'science': dict(ja='科学力 科学 技術 科学者', en='science scientist scientific technology', fr='technologie science scientifique', de='wissenschaftlich wissenschaftler technologie wissenschaft'),
     'born': dict(ja='生まれる 誕生 生まれ変わる', en='born birth', fr='naître naissance', de='geboren entstehen geburt'),
     'rock': dict(ja='岩', en='rock', fr='roche rocher', de='fels felsen gestein')}
D = {k: {L: set(v.split()) for L, v in d.items()} for k, d in D.items()}; TX = {}
for f in glob.glob(C.p('messages', '*.pkl.gz')):
    for q in pickle.load(gzip.open(f)):
        if q[0] in info: TX[q[0]] = q[4]
KC = dict(NO='の ', WO='を ', WA='は ', NI='に ', GA='が ', TTE='って', TA='た', TO='と ', DE='で ', MO='も ', DA='だ', KA='か')
def clean(t):
    t = re.sub(r'\{text_start\}', '', t or ''); t = re.sub(r'\{([^|{}]*)\|[^{}]*\}', r'\1', t); t = re.sub(r'<([A-Z]+)>', lambda m: KC.get(m[1], ' '), t).replace('#MON', 'POKéMON').replace('#', 'POKé')
    return re.sub(r'\s+', ' ', re.sub(r'(?<=[a-zà-ÿ])-\s+(?=[a-zà-ÿ])', '-', re.sub(r'<[^>]*>|\\[nrcl]|\[VAR[^\]]*\]|[@\u00ad\x00-\x1f]', ' ', t))).strip()
W = {}
for L in LN: W[L] = {x[0]: (x[3], set(x[6])) for x in pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))['recs'] if x[0] in info}
FIRST = {}
for r in sorted(tags, key=lambda r: int(r['national_number'])):
    if side(r) == 'target': FIRST.setdefault(r['evolution_line'], r['species'])
S1 = []
for L in LN:
    for r in rd(C.p('mineral', f'groupings43_{L}.tsv')):
        if r['group'] != 'genderless': continue
        n = collections.defaultdict(set)
        for u, (ln, ws) in W[L].items():
            if r['word'] in ws: n[side(info[u])].add(ln)
        S1.append([{'mineral': '1. gendered Mineral', 'all': '2. all Pokémon', 'all but legendary': '2b. all, without Legendary etc.'}[r['characteristic']], LN[L], r['word'], rom(r['word']) if L == 'ja' else '', len(n['target']), len(n['gendered']), float(r['chance']), ', '.join(sorted(FIRST[x] for x in n['target']))])
S1.sort(key=lambda r: (r[0], list(LN.values()).index(r[1]), r[6]))
S2 = []; S3 = []
for m, d in D.items():
    for L in LN:
        n = collections.defaultdict(set)
        for u, (ln, ws) in W[L].items():
            if d[L] & ws: n[side(info[u])].add(ln)
        S2.append([m, LN[L], len(n['target']), 18, None, len(n['gendered']), 23, None, len(n['other'] | n['gendered']), 523, None, ', '.join(sorted(FIRST[x] for x in n['target'])), ' '.join(sorted(d[L]))])
    seen = set()
    for r in sorted(tags, key=lambda r: int(r['national_number'])):
        u = r['message']
        if side(r) == 'other' or m == 'rock' and side(r) == 'target': continue
        hit = [L for L in LN if d[L] & W[L].get(u, (0, set()))[1]]
        if not hit: continue
        t = [clean(TX[u].get(L) or (TX[u].get('ja-Hrkt') if L == 'ja' else '')) for L in LN]; k = (r['species'], re.sub(r'\W', '', t[1] or t[0]).lower())
        if k in seen: continue
        seen.add(k); S3.append([m, 'genderless' if side(r) == 'target' else 'gendered', r['species'], u, ', '.join(LN[L] for L in hit), *t])
wb = Workbook(); wb.remove(wb.active); F = Font(name='Arial', size=10); HF = Font(name='Arial', size=10, bold=True, color='FFFFFF'); FI = PatternFill('solid', fgColor='3B4A6B')
def sheet(name, head, rows, wid):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, a in enumerate(wid): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = a
    for q in ws.iter_rows():
        for c in q: c.font = F; c.alignment = Alignment(wrap_text=True, vertical='top')
    for c in ws[1]: c.font = HF; c.fill = FI
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions; return ws
sheet('How to read', ['Pokédex entries of the 32 genderless Pokémon of the Mineral Egg Group (18 evolution lines)'], [[t] for t in (
 'Comparison 1: the 53 gendered Pokémon of the Mineral Egg Group (23 evolution lines). Comparison 2: all other Pokémon (523 evolution lines). 2b leaves out Legendary and Mythical Pokémon, Ultra Beasts and Paradox Pokémon.',
 'Counted on 31 December 2026. This file replaces the two of 30 December. In the first of those, 356 Pokédex entries, most of them from Scarlet and Violet, had counted under the wrong Pokémon; against the second, French lier (to link) replaces technologie in comparison 2.',
 'Every count is a number of evolution lines whose entries have the word, not a number of uses. The Nincada line is on both sides: Shedinja among the 18, Nincada and Ninjask among the others.',
 'Sheet "Key words": the words that pass the test: at least 3 lines, at least twice as often as lines with a similar amount of text, chance under 1 in 1,000. In comparison 1 no word passes for the genderless Pokémon; for the gendered ones 岩 (iwa, rock) does: 10 of 23 lines, none of the 18.',
 'Sheet "Meanings": several words of one meaning counted together. Claude chose the words after seeing the key words, so these counts describe and do not test.',
 'Sheets "Control counts" and "Control Pokémon": the reverse check. Every Pokémon (species, not lines) whose Japanese entries have one of five key words, sorted by group.',
 'Sheet "Entries": the entries behind the meanings, for the genderless and the gendered Mineral Pokémon. The same English text of a species is given once.')], [130])
sheet('Key words', ['Comparison', 'Language', 'Word', 'Romaji', 'Genderless Mineral lines (of 18)', 'Gendered Mineral lines (of 23)', 'Chance', 'Lines (first genderless species)'], S1, [28, 11, 16, 14, 16, 16, 11, 70])
ws = sheet('Meanings', ['Meaning', 'Language', 'Genderless Mineral', 'of', 'share', 'Gendered Mineral', 'of', 'share', 'All other Pokémon', 'of', 'share', 'Lines (first genderless species)', 'Words counted'], S2, [11, 11, 12, 6, 8, 12, 6, 8, 12, 6, 8, 60, 50])
for i in range(2, ws.max_row + 1):
    for a, b, c in ('CDE', 'FGH', 'IJK'): ws[f'{c}{i}'] = f'={a}{i}/{b}{i}'; ws[f'{c}{i}'].number_format = '0%'; ws[f'{c}{i}'].font = F
sheet('Entries', ['Meaning', 'Group', 'Species', 'Message', 'Found in', 'Japanese', 'English', 'French', 'German'], S3, [10, 11, 13, 28, 16, 42, 48, 48, 48])
# control (user, 12-30): every Pokémon whose Japanese entries have one of the key words, with its group
def grp(r):
    g = r['gender']
    return ('Genderless Mineral' if mn(r) else 'Genderless, other Egg Group') if g == 'Gender unknown' else ('Gendered Mineral' if mn(r) else 'Gendered, other Egg Group') if g == 'Gender known' else g
SPC = {}
for r in tags: SPC.setdefault(r['species'], r)
NG = collections.Counter(grp(r) for r in SPC.values()); CW = ['謎', '何故', '空中', '浮かぶ', '宇宙']; S4 = []; S5 = []; GO = ['Genderless Mineral', 'Genderless, other Egg Group', 'Gendered Mineral', 'Gendered, other Egg Group', 'Legendary', 'Mythical', 'Ultra Beast', 'Paradox Pokémon']
for w in CW:
    hit = {}
    for r in sorted(tags, key=lambda r: (int(r['national_number']), r['message'])):
        if w in W['ja'].get(r['message'], (0, ()))[1]: hit.setdefault(r['species'], r['message'])
    c = collections.Counter(grp(SPC[x]) for x in hit)
    for g in GO: S4.append([w, rom(w), g, c[g], NG[g], None])
    for x, u in sorted(hit.items(), key=lambda q: (GO.index(grp(SPC[q[0]])), int(SPC[q[0]]['national_number']))):
        r = SPC[x]; S5.append([w, rom(w), grp(r), x, ' / '.join(t for t in (r['type_1'], r['type_2']) if t), ' / '.join(t for t in (r['egg_group_1'], r['egg_group_2']) if t), u, clean(TX[u].get('ja') or TX[u].get('ja-Hrkt')), clean(TX[u].get('en'))])
ws = sheet('Control counts', ['Word', 'Romaji', 'Group', 'Pokémon with the word', 'Pokémon in the group', 'Share'], S4, [10, 12, 30, 14, 14, 9])
for i in range(2, ws.max_row + 1): ws[f'F{i}'] = f'=D{i}/E{i}'; ws[f'F{i}'].number_format = '0%'; ws[f'F{i}'].font = F
sheet('Control Pokémon', ['Word', 'Romaji', 'Group', 'Species', 'Types', 'Egg Groups', 'Message (first entry with the word)', 'Japanese', 'English'], S5, [9, 11, 26, 14, 16, 20, 28, 46, 52])
print('control', len(S4), len(S5))
for r in wb['Key words'].iter_rows(min_row=2, min_col=7, max_col=7): r[0].number_format = '0.00000'
wb.save(os.path.join(sys.argv[1], 'Genderless Mineral Pokedex words.xlsx')); print(len(S1), len(S2), len(S3))
for r in S1: print(*r)
for r in S2: print(*[x for x in r[:11] if x is not None])
