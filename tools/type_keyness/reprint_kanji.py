"""Kanji spellings for kana-only Japanese lines, taken from the games themselves (12-21).

Games written only in kana (Red/Blue to HeartGold/SoulSilver, Ranch) reprint many Pokédex entries and move descriptions in
later games that have both a kana (ja-Hrkt) and a kanji (ja) version. When a kana-only line's text is identical to a later
kana line (spaces, line-break codes and punctuation ignored), the later game's kanji line is the same text spelled in kanji.
Output: align/kanji_for_kana.json = {type: {row index: kanji text}} and a coverage report."""
import os, re, csv, json, unicodedata, collections, sys
sys.path.insert(0, '/home/claude/types')
from load import load
PC = '/home/claude/pc_clean'
KANA_ONLY = ['RedBlue', 'Yellow', 'GoldSilver', 'Crystal', 'Stadium2', 'RubySapphire', 'Emerald', 'FireRedLeafGreen',
             'DiamondPearl', 'Platinum', 'HeartGoldSoulSilver', 'Ranch']
BOTH = [g for g in sorted(os.listdir(PC)) if os.path.isdir(os.path.join(PC, g))
        and any(f.startswith('ja_') for f in os.listdir(os.path.join(PC, g)))
        and any(f.startswith('ja-Hrkt_') for f in os.listdir(os.path.join(PC, g)))]
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'\\[a-z]|\[[^\]]*\]|\{[^}]*\}|<[^>]*>', '', s)
    return re.sub(r'[\s、。,.!?！？・…「」『』（）()ー~〜―-]', '', s)
index = {}
for g in BOTH:
    gdir = os.path.join(PC, g)
    for q in sorted(f for f in os.listdir(gdir) if f.startswith('qid_')):
        stem = q[4:]
        pk, pj = os.path.join(gdir, f'ja-Hrkt_{stem}'), os.path.join(gdir, f'ja_{stem}')
        if not (os.path.exists(pk) and os.path.exists(pj)): continue
        K = open(pk, encoding='utf-8-sig').read().split('\n'); J = open(pj, encoding='utf-8-sig').read().split('\n')
        for k, j in zip(K, J):
            nk = norm(k)
            if len(nk) >= 6 and j.strip() and nk not in index: index[nk] = (j, g)
print('kana -> kanji index from', BOTH, ':', len(index), 'texts')
rows = list(csv.reader(open('/home/claude/types/corpus_types/line_types.tsv', encoding='utf-8'), delimiter='\t'))[1:]
by_type = collections.defaultdict(list)
for r in rows: by_type[r[0]].append(r)
out, cov = {}, collections.Counter()
for T, rs in by_type.items():
    if not os.path.exists(f"/home/claude/types/corpus_types/{T}/ja_text.txt"): continue
    orig = open(f'/home/claude/bak/k5/{T}_ja_text.txt', encoding='utf-8').read().split('\n') if os.path.exists(f'/home/claude/bak/k5/{T}_ja_text.txt') \
        else open(f'/home/claude/types/corpus_types/{T}/ja_text.txt', encoding='utf-8').read().split('\n')
    m = {}
    for n, r in enumerate(rs):
        if r[2] not in KANA_ONLY: continue
        t = orig[n] if n < len(orig) else ''
        if not t.strip(): continue
        cov[(r[2], r[3], 'rows')] += 1
        hit = index.get(norm(t))
        if hit:
            m[n] = hit[0]; cov[(r[2], r[3], 'matched')] += 1
    out[T] = m
json.dump(out, open('/home/claude/types/align/kanji_for_kana.json', 'w'), ensure_ascii=False)
tot = collections.Counter()
for (g, kind, what), n in cov.items(): tot[(kind, what)] += n
print('Pokédex rows', tot[('dex', 'rows')], 'matched', tot[('dex', 'matched')], '| move rows', tot[('move', 'rows')], 'matched', tot[('move', 'matched')])
for g in KANA_ONLY:
    print(f'  {g}: dex {cov[(g, "dex", "matched")]}/{cov[(g, "dex", "rows")]}, moves {cov[(g, "move", "matched")]}/{cov[(g, "move", "rows")]}')
