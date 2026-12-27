"""The Japanese text each message is counted from (step 1.3 of drafts/proposed-method.md; rulebook 5.9a, 12-21).

1. Which file: the kanji text (ja) where the game has one, else the kana text (ja-Hrkt). Kana-only games (KANA_ONLY):
   Red/Blue to HeartGold/SoulSilver, Ranch, Box, Dream Radar.
2. Kanji reprints: a kana-only line whose text is the kana text (ja-Hrkt) of a line of a game with kanji text is counted
   from that line's kanji text (as reprint_kanji.py: spaces, codes and punctuation ignored, 6 characters or more; the
   earliest such game in release order). (new, 12-26) The reprint's text must hold kanji: HOME, for one, gives the old
   kana Pokédex entries as its kanji text too, and a line counted from such a "reprint" lost the respellings of the
   kana-only games (225 lines).
3. The hand respellings of the type keyness work (ja_respell.py), each in its original scope.
4. (new, 12-26) Speech written in katakana goes to hiragana (ja_kata.py), and lines the game garbles on purpose are read
   as the words they stand for (inputs/restored_lines.tsv, config.restored()).
Output build/ja_text/<Game>.pkl.gz: {uid: (text after freq.clean, source, [(rule, count)])}; source is ja, ja-Hrkt or
reprint:<uid>. build/manifest/ja_prep.tsv: counts per game and rule; ja_katakana.tsv: every kind of rule 4's respelling."""
import os, re, gzip, pickle, unicodedata, collections, csv
import config as C
import freq as F
import ja_respell as R
import ja_kata as KT
from toklib import preclean
KANA_ONLY = {'RedBlue', 'Yellow', 'GoldSilver', 'Crystal', 'Stadium2', 'RubySapphire', 'Emerald', 'FireRedLeafGreen',
             'DiamondPearl', 'Platinum', 'HeartGoldSoulSilver', 'Ranch', 'Box', 'DreamRadar'}
NO_HANA = {'HOME', 'Bank'}
KAN = re.compile(r'[\u4e00-\u9fff々]')
DEXMOVE = {r['message_id']: r['kind'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'\\[a-z]|\[[^\]]*\]|\{[^}]*\}|<[^>]*>', '', s)
    return re.sub(r'[\s、。,.!?！？・…「」『』（）()ー~〜―-]', '', s)
games = [g for g in C.ORDER if os.path.exists(C.p('messages', f'{g}.pkl.gz'))]
assert set(games) == {f[:-7] for f in os.listdir(C.p('messages'))}, 'game missing from config.ORDER'
index = {}
for g in games:
    if g in KANA_ONLY: continue
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        if 'ja' in t and 'ja-Hrkt' in t and KAN.search(t['ja']):   # (new, 12-26) a reprint only counts if it has kanji
            nk = norm(t['ja-Hrkt'])
            if len(nk) >= 6 and nk not in index: index[nk] = (t['ja'], uid)
print('kana -> kanji index:', len(index), 'texts', flush=True)
stats, kata, where = collections.Counter(), collections.Counter(), {}
for g in games:
    out = {}
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        if 'ja' in t and g not in KANA_ONLY: raw, src = t['ja'], 'ja'
        elif 'ja-Hrkt' in t: raw, src = t['ja-Hrkt'], 'ja-Hrkt'
        elif 'ja' in t: raw, src = t['ja'], 'ja'
        else: continue
        kana = g in KANA_ONLY
        if kana:
            hit = index.get(norm(raw))
            if hit: raw, src = hit[0], 'reprint:' + hit[1]; kana = False
        text = F.clean(preclean(C.restored(mid, 'ja', raw)))
        tr = ' '.join(t.get(l, '') for l in ('en', 'fr', 'de'))
        text, log = R.apply(text, kana, True, g not in NO_HANA, mid in DEXMOVE, tr)
        text, ch = KT.respell(text)
        if ch: log = list(log) + [('katakana', len(ch))]
        for c in ch: kata[c] += 1; where.setdefault(c, (uid, text))
        out[uid] = (text, src, log)
        stats[(g, 'lines')] += 1; stats[(g, src.split(':')[0])] += 1
        for rule, k in log: stats[(g, 'rule ' + rule)] += k
    with gzip.open(C.p('ja_text', f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
    print(g, len(out), stats[(g, 'reprint')], flush=True)
with open(C.p('manifest', 'ja_prep.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['game', 'what', 'count'])
    for (g, what), n in sorted(stats.items()): w.writerow([g, what, n])
with open(C.p('manifest', 'ja_katakana.tsv'), 'w', encoding='utf-8', newline='') as fh:   # every kind of respelling, with an example
    w = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, quotechar=None, escapechar='\\')
    w.writerow(['katakana', 'respelled', 'times', 'first_uid', 'text'])
    for c, n in sorted(kata.items(), key=lambda x: (-x[1], x[0])): w.writerow([*c, n, where[c][0], re.sub(r'\s+', ' ', where[c][1])[:200]])
