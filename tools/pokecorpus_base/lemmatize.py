"""Dictionary forms of the English, French and German tokens (step 1.4 of drafts/proposed-method.md).

forms.py (tools/keyness, commit 8fbabab) with the extras the type keyness builders passed to it (rebuild5.py):
Pokémon species names kept as written, en leaves -> leaf and minigears -> minigear, the German defix.POST corrections;
English -e rule judged by the general corpus's word forms (general_corpus/word_forms_en.tsv.gz). The two tables the
module needs (form counts, capital shares) are counted over every token of the base. Then REMAP_L (one spelling, two
words, decided by the line) and FIX5 (abbreviations, stems; None = not counted), as rebuild5.py applies them.
FIX5 applies as it stands to Pokédex entries and move descriptions, where it was made; elsewhere only the entries
latin_fixes.GENERAL and DIGIT name (see there). Joined tokens (names, type compounds, game terms) keep their joined form.
Then the spelling rules of spellings.py (step 1.7).
Output build/forms/<lang>/<Game>.pkl.gz: {uid: (forms, fixes, also)}: forms[i] is token i's dictionary form ('' = not
counted); fixes {i: code}: 'remap', 'fix5', 'fix5-drop', 'blasen', 'klauen', 'stutter', 'drawn-out', 'dialect', 'fused';
also {i: further words} for fused forms (gonna -> go, also 'to')."""
import sys, os, gzip, pickle, collections, re, csv
import config as C
import forms as FM
import latin_fixes as LF
LANG = sys.argv[1]
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
vocab, capn = collections.Counter(), collections.Counter()
for g in games:
    for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
        for s, raw, pos, flag in rec.get(LANG, ()):
            if pos: continue
            vocab[raw] += 1; capn[raw] += flag & 1
cap = {w: capn[w] / n for w, n in vocab.items()}
print(LANG, 'word forms', len(vocab), 'tokens', sum(vocab.values()), flush=True)
kw = {}
if LANG == 'en':
    iv, ic = FM.load_word_forms(os.path.join(C.GC, 'word_forms_en.tsv.gz')); kw = {'ing_vocab': iv, 'ing_cap': ic}
xl = {k: v for k, v in LF.POST.items() if k not in FM.LEMMA_FIX['de']} if LANG == 'de' else {}
F = FM.Forms(LANG, cap_share=cap, vocab=vocab, names=LF.NAMES[LANG], extra_surface=LF.EXTRA_SURFACE.get(LANG, {}),
             extra_lemma=xl, ing_rule=True, **kw)
FIX5 = LF.FIX5_ALL[LANG]; RL = LF.REMAP_L_ALL.get(LANG, {})
GEN = LF.GENERAL[LANG]; DIG = LF.DIGIT.get(LANG, {})
DM = {r['message_id'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'dex_move_lines.tsv'), encoding='utf-8'), delimiter='\t')}
import freq as Fq, joinnames as JN, unicodedata
from toklib import prenorm, preclean
def after_digit(text, toks):
    """For each token: does it stand right after a digit (or ° / %) in the text it was cut from?"""
    out, pos = [], 0
    for s, raw, pos_, flag in toks:
        k = text.find(s, pos)
        if k < 0: out.append(False); continue
        out.append(k > 0 and (text[k - 1].isdigit() or text[k - 1] in '°%')); pos = k + len(s)
    return out
import spellings as SP
REF = SP.reference(LANG, vocab)
stats = collections.Counter()
for g in games:
    MS = pickle.load(gzip.open(C.p('messages', f'{g}.pkl.gz')))
    M = {m[0]: m[4] for m in MS}; mids = {m[0]: m[1] for m in MS}; del MS
    out = {}
    for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
        toks = rec.get(LANG)
        if not toks: continue
        forms, fixes = [], {}
        dexmove = mids[uid] in DM
        digit = None
        if not dexmove and any(x[1] in DIG for x in toks):
            digit = after_digit(unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(M[uid].get(LANG, ''))), LANG)), toks)
        for i, (s, raw, pos, flag) in enumerate(toks):
            if pos:   # joined name, type compound or game term
                forms.append(raw); continue
            if LANG == 'de' and raw == 'klauen' and cap.get(raw, 0) >= 0.5:
                L = 'klaue'; fixes[i] = 'klauen'
            else:
                L = F.lemma(raw)
                L = raw if L is None else L
                if flag & 2: fixes[i] = 'blasen'
            if L in RL:
                nw, fld, rx = RL[L]
                if re.search(rx, M[uid].get(fld, ''), re.I if fld == 'en' else 0): L = nw; fixes[i] = 'remap'
            if dexmove:
                if L in FIX5 and raw in LF.FIX5_ONLY_FROM.get((LANG, L), {raw}):
                    nw = FIX5[L]
                    if nw is None: L = ''; fixes[i] = 'fix5-drop'
                    else: L = nw; fixes[i] = 'fix5'
            elif L in DIG and digit is not None and digit[i]:
                nw = DIG[L]
                if nw is None: L = ''; fixes[i] = 'fix5-drop'
                else: L = nw; fixes[i] = 'fix5'
            elif L in GEN and raw not in LF.GENERAL_NOT_FROM.get((LANG, L), ()) and raw in LF.GENERAL_ONLY_FROM.get((LANG, L), {raw}):
                nw = GEN[L]
                if nw is None: L = ''; fixes[i] = 'fix5-drop'
                else: L = nw; fixes[i] = 'fix5'
            forms.append(L)
        also = {}
        SP.apply(LANG, unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(M[uid].get(LANG, ''))), LANG)),
                 toks, forms, fixes, also, F.lemma, REF)
        for c in fixes.values(): stats[c] += 1
        out[uid] = (forms, fixes, also)
    with gzip.open(C.p('forms', LANG, f'{g}.pkl.gz'), 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
print(LANG, dict(stats), flush=True)
