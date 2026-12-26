"""The cleaned PokéCorpus: one set of tables per game (step 1 of drafts/proposed-method.md, done once).

build/tables/<Game>/
  messages.tsv.gz      one row per message: uid, message_id, file, row, original language, Japanese source, the
                       language status of each version (langid.py), dex/move, reprint group and its first message,
                       the Japanese respellings applied (ja_respell.py)
  tokens_ja.tsv.gz     uid, i, surface, raw, pos, proper, form, also, fix
  tokens_en.tsv.gz     uid, i, surface, raw, capital, form, also, fix (also fr, de)
  tokens_ko.tsv.gz     uid, i, surface, form, tag
  align_<a>-<b>.tsv.gz uid, links ("i-j" pairs, Japanese or first language first)
raw = the tokenizer's form; form = the dictionary form the word counts under ('' = counted in the token before it, or
not counted); also = a second word a split reading counts under (Japanese), or the further words of a fused form (gonna -> go, also 'to'); fix = what changed raw into form.
build/tables/corrections.tsv.gz: every correction, one line each: game, uid, lang, i, raw, form, fix.
Text is UTF-8, tab-separated, no quoting; a tab or newline inside a field is replaced by a space."""
import os, gzip, pickle, csv, collections, json
import config as C
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
GROUP = pickle.load(gzip.open(C.p('reprints', 'groups.pkl.gz')))
DM = {r['message_id']: r['kind'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}
PAIRS = [p for p in ('ja-en', 'ja-fr', 'ja-de', 'ja-ko', 'en-fr', 'en-de', 'fr-de') if os.path.exists(C.p('align', f'{p}.pkl.gz'))]
AL = {p: pickle.load(gzip.open(C.p('align', f'{p}.pkl.gz'))) for p in PAIRS}
def clean(x): return str(x).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
def writer(path):
    fh = gzip.open(path, 'wt', encoding='utf-8', compresslevel=9, newline='')
    return fh, csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, escapechar=None, quotechar=None)
counts = collections.Counter()
cfh, cw = writer(C.p('tables', 'corrections.tsv.gz')); cw.writerow(['game', 'uid', 'lang', 'i', 'raw', 'form', 'fix'])
for g in games:
    tok = pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz')))
    LG = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    JT = pickle.load(gzip.open(C.p('ja_text', f'{g}.pkl.gz')))
    FM = {L: pickle.load(gzip.open(C.p('forms', L, f'{g}.pkl.gz'))) for L in ('ja', 'en', 'fr', 'de')}
    fh, w = writer(C.p('tables', g, 'messages.tsv.gz'))
    w.writerow(['uid', 'message_id', 'file', 'row', 'original', 'ja_source', 'ja', 'ja-Hrkt', 'en', 'fr', 'de', 'kind', 'group', 'group_first', 'respellings'])
    for uid, mid, stem, row, t in pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz'))):
        orig, ver = LG.get(uid, ('', {}))
        js = JT.get(uid, ('', '', []))
        grp, first = GROUP.get(uid, ('', ''))
        w.writerow([uid, mid, stem, row, orig, js[1], *(ver.get(l, '') for l in ('ja', 'ja-Hrkt', 'en', 'fr', 'de')),
                    DM.get(mid, ''), grp, first, ';'.join(f'{r}:{n}' for r, n in js[2])])
        counts['messages'] += 1
    fh.close()
    fh, w = writer(C.p('tables', g, 'tokens_ja.tsv.gz')); w.writerow(['uid', 'i', 'surface', 'raw', 'pos', 'proper', 'form', 'also', 'fix'])
    for uid, (forms, fixes, also) in FM['ja'].items():
        for i, (s, raw, pos, flag) in enumerate(tok[uid]['ja']):
            fx = fixes.get(i, '')
            w.writerow([uid, i, clean(s), clean(raw), pos, flag & 1, clean(forms[i]), also.get(i, ''), fx])
            counts['tokens ja'] += 1
            if fx: cw.writerow([g, uid, 'ja', i, clean(raw), clean(forms[i]), fx]); counts['corrections ja'] += 1
            if i in also: cw.writerow([g, uid, 'ja', i, clean(raw), also[i], 'also'])
    fh.close()
    for L in ('en', 'fr', 'de'):
        fh, w = writer(C.p('tables', g, f'tokens_{L}.tsv.gz')); w.writerow(['uid', 'i', 'surface', 'raw', 'capital', 'form', 'also', 'fix'])
        for uid, (forms, fixes, also) in FM[L].items():
            for i, (s, raw, pos, flag) in enumerate(tok[uid][L]):
                fx = fixes.get(i, '') or (('joined:' + pos) if pos else '')
                w.writerow([uid, i, clean(s), clean(raw), flag & 1, clean(forms[i]), also.get(i, ''), fx])
                counts[f'tokens {L}'] += 1
                if fixes.get(i): cw.writerow([g, uid, L, i, clean(raw), clean(forms[i]), fixes[i]]); counts[f'corrections {L}'] += 1
        fh.close()
    fh, w = writer(C.p('tables', g, 'tokens_ko.tsv.gz')); w.writerow(['uid', 'i', 'surface', 'form', 'tag'])
    for uid, r in tok.items():
        for i, (s, raw, tag, flag) in enumerate(r.get('ko', ())):
            w.writerow([uid, i, clean(s), clean(raw), tag]); counts['tokens ko'] += 1
    fh.close()
    uids = set(tok)
    for p in PAIRS:
        fh, w = writer(C.p('tables', g, f'align_{p}.tsv.gz')); w.writerow(['uid', 'links'])
        for uid in tok:
            lk = AL[p].get(uid)
            if lk is not None: w.writerow([uid, ' '.join(f'{a}-{b}' for a, b in lk.tolist())]); counts[f'aligned {p}'] += 1
        fh.close()
    print(g, flush=True)
cfh.close()
json.dump(counts, open(C.p('tables', 'counts.json'), 'w'), indent=1, ensure_ascii=False)
print(dict(counts))
