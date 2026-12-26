"""Read every message of PokéCorpus (pinned commit) into one file per game.

Output build/messages/<Game>.pkl.gz: list of (uid, message_id, file, row, {lang: text}) for every row of every
qid_<file>.txt that names a message, with the text of each language in config.LANGS_READ that has the row
(empty rows, %null% and [NULL] left out). Lines PokéCorpus marks as localization tests (ローカライズテスト) are left
out, as freq.py leaves them out. build/manifest/inventory.tsv: messages per game and file, and per language;
build/manifest/source_files.tsv: SHA-256 of every corpus file read."""
import os, gzip, pickle, hashlib, collections, csv
import config as C
inv, files = [], []
seen = {}
dups = 0
for g in sorted(os.listdir(C.PC)):
    gd = os.path.join(C.PC, g)
    if not os.path.isdir(gd): continue
    out = []
    stems = sorted(f[4:-4] for f in os.listdir(gd) if f.startswith('qid_') and f.endswith('.txt'))
    for stem in stems:
        cols = {}
        for lang in ['qid'] + C.LANGS_READ:
            path = os.path.join(gd, f'{lang}_{stem}.txt')
            if os.path.exists(path):
                raw = open(path, 'rb').read()
                files.append((g, f'{lang}_{stem}.txt', len(raw), hashlib.sha256(raw).hexdigest()))
                cols[lang] = raw.decode('utf-8-sig').split('\n')
        Q = cols.pop('qid')
        n = collections.Counter(); test = 0
        for i, q in enumerate(Q):
            q = q.strip()
            if not q or q.startswith('~~~') or q.startswith('Text File'): continue
            t = {l: c[i].rstrip('\r') for l, c in cols.items() if i < len(c) and c[i].strip() not in C.NULL}
            if any('ローカライズテスト' in x for x in t.values()): test += 1; continue
            k = seen.get(q, 0) + 1; seen[q] = k
            if k > 1: dups += 1
            uid = q if k == 1 else f'{q}~{k}'   # PokéCorpus repeats a few message IDs (131); later rows get ~2, ~3
            out.append((uid, q, stem, i, t))
            n['messages'] += 1
            for l in t: n[l] += 1
        inv.append((g, stem, n['messages'], test, *(n[l] for l in C.LANGS_READ)))
    with gzip.open(C.p('messages', f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
    print(g, len(out), flush=True)
with open(C.p('manifest', 'inventory.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['game', 'file', 'messages', 'localization_tests_left_out'] + C.LANGS_READ); w.writerows(inv)
with open(C.p('manifest', 'source_files.tsv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, delimiter='\t', lineterminator='\n')
    w.writerow(['game', 'file', 'bytes', 'sha256']); w.writerows(files)
print('messages', sum(seen.values()), 'ids', len(seen), 'repeated ids (rows given ~2, ~3)', dups)
