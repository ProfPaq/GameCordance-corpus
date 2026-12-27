"""Tokens of every message of one game, in Japanese, English, French, German and Korean, in the order they stand.

Japanese, English, French, German: as the type keyness builders count them (rebuild5.py, align_prep.py), on the whole
text: freq.clean; line-break hyphens repaired (prenorm); official names, type compounds and game terms joined into one
token in all four languages (joinnames.py; rulebook 5.9a, 12-20 and 12-22); Japanese by UniDic, its kana by the kana
tagger (toklib.toks_ja, kanatag/), katakana runs joined; French and German hyphenated words whole, English "Mega" + a capitalised word one term (rulebook 5.9a, 12-20);
German noun Blasen apart from the verb blasen. Japanese text from prep_ja.py. Korean: Kiwi, content words only, as
ko_prep.py (evidence for the kana fix).
A token is (surface, raw, pos, flag): raw is the tokenizer's form (UniDic lemma; lower-cased word; a joined token's
name such as hyperstrahl〈move〉), pos the UniDic part of speech, the joined token's kind, or the Kiwi tag; flag is
1 for a proper noun (Japanese) or a capital (English, French, German), 2 for German Blasen counted as the noun.
Output build/tok/<Game>.pkl.gz: {uid: {lang: [token, ...]}}."""
import sys, os, re, gzip, pickle, unicodedata, csv
import config as C
import freq as F
import joinnames as JN
from toklib import prenorm, preclean, toks_latin, toks_ja, toks_ko
GAME = sys.argv[1]
WANT = sys.argv[2].split(',') if len(sys.argv) > 2 else ['ja', 'en', 'fr', 'de', 'ko']
DEXMOVE = {r['message_id']: r['kind'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}

M = pickle.load(gzip.open(C.p('messages', f'{GAME}.pkl.gz')))
JT = pickle.load(gzip.open(C.p('ja_text', f'{GAME}.pkl.gz')))
out = {}
for uid, mid, stem, row, t in M:
    rec = {}
    if any(l in WANT for l in ('ja', 'en', 'fr', 'de')):
        v = {l: prenorm(F.clean(preclean(C.restored(mid, l, t.get(l, '')))), l) for l in ('en', 'fr', 'de')}
        v['ja'] = JT[uid][0] if uid in JT else ''
        h, txt = JN.hits(v, move=DEXMOVE.get(mid) == 'move')
        for lang in ('ja', 'en', 'fr', 'de'):
            if lang not in WANT or not txt[lang].strip(): continue
            if lang == 'ja':
                rec[lang] = toks_ja(txt[lang], [(a, b, tok, JN.TOKEN_INFO.get(tok, ('name',))[0]) for a, b, tok in h[lang]] or ())
                continue
            s, i, seq = txt[lang], 0, []
            tk = lambda x, L=lang: toks_latin(x, L)
            for a, b, tok in h[lang]:
                seq += tk(s[i:a])
                seq.append((s[a:b], tok, JN.TOKEN_INFO.get(tok, ('name',))[0], 0)); i = b
            seq += tk(s[i:])
            rec[lang] = seq
    if 'ko' in WANT and t.get('ko'):
        rec['ko'] = toks_ko(t['ko'])
    if rec: out[uid] = rec
tag = '' if len(sys.argv) <= 2 else '.' + sys.argv[2].replace(',', '+')
with gzip.open(C.p('tok', f'{GAME}{tag}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
print(GAME, tag, len(out), flush=True)
