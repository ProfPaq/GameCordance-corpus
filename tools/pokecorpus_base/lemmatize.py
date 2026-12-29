"""Dictionary forms of the English, French and German tokens (step 1.4 of drafts/proposed-method.md).

forms.py (tools/keyness, commit 8fbabab) with the extras the type keyness builders passed to it (rebuild5.py):
Pokémon species names kept as written, en leaves -> leaf and minigears -> minigear, the German defix.POST corrections;
English -e rule judged by the general corpus's word forms (general_corpus/word_forms_en.tsv.gz). The two tables the
module needs (form counts, capital shares) are counted over every token of the base. Then REMAP_L (one spelling, two
words, decided by the line) and FIX5 (abbreviations, stems; None = not counted), as rebuild5.py applies them.
FIX5 applies as it stands to Pokédex entries and move descriptions, where it was made; elsewhere only the entries
latin_fixes.GENERAL and DIGIT name (see there). Joined tokens (names, type compounds, game terms) keep their joined form.
Then the spelling rules of spellings.py (step 1.7) and what only the marks show (signs.py: K.O., °C, *sigh*).
(new, 12-26) What forms.py gets wrong is corrected by inputs/word_forms_<lang>.tsv (wordforms.py): 17,500 word forms that it
filed under the wrong word or left inflected (German participles, adjectives and compounds, English -ing forms, French
participles and missing accents). A word form in the table skips latin_fixes.GENERAL, which mended some of the same errors for the
word it was made for only (funk, drachen). BYLINE: one spelling, two words, decided by the English line (weiß: wissen or white;
aura: avoir or the aura; rose: rise or the flower). (12-27) Word forms that belong to two words (left, bleibe, parti) go where the
words beside them put them: twoforms.py. The two count tables of forms.py are taken over lines written in the
language only (langid.py). build/forms/<lang>/_map.pkl: {word form: dictionary form}, for the general corpus and the other
franchises (steps35/general_rates.py, others.py).
build/forms/<lang>/_split.pkl: {word form decided by the line: {'low', 'cap': uses under each dictionary form, without and with a capital}}.
Output build/forms/<lang>/<Game>.pkl.gz: {uid: (forms, fixes, also)}: forms[i] is token i's dictionary form ('' = not
counted); fixes {i: code}: 'remap', 'fix5', 'fix5-drop', 'blasen', 'klauen', 'stutter', 'drawn-out', 'dialect', 'fused', and those of signs.py;
also {i: further words} for fused forms (gonna -> go, also 'to')."""
import sys, os, gzip, pickle, collections, re, csv
import config as C
import forms as FM
import latin_fixes as LF
LANG = sys.argv[1]
games = [g for g in C.ORDER if os.path.exists(C.p('tok', f'{g}.pkl.gz'))]
vocab, capn = collections.Counter(), collections.Counter()
for g in games:
    lang = pickle.load(gzip.open(C.p('lang', f'{g}.pkl.gz')))
    for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
        if not C.tr_usable(lang.get(uid), LANG): continue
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
import wordforms
lem = wordforms.Lemma(LANG, F)
def _low(t): return (t or '').lower()
_KNOW = re.compile(r"\b(?:know\w*|knew|tell|sure|idea|remember\w*|understand|dunno|forg[eo]t\w*|wonder|aware|recall|learn\w*)\b")
_WHITE = re.compile(r'\b(?:white\w*|pale|snowy|ivory)\b')
_SKILL = re.compile(r"\b(?:adept\w*|skil\w*|deft\w*|dexter\w*|nimbl\w*|clever\w*|agil\w*|adroit\w*|art\w*|smart\w*|craft\w*|expert\w*|talent\w*|handy|cunning\w*|ingenious\w*|tactful\w*|good (?:at|with)|great (?:at|with)|masterful\w*|proficient\w*)\b")
_HIGH = re.compile(r'\b(?:high\w*|tall\w*|great\w*|elevated|large\w*|steep\w*|lofty|more|most|extreme\w*)\b')
_ROSE_BEFORE = {'a', 'red', 'blue', 'white', 'pink', 'black', 'wild', 'golden', 'beautiful', 'single', 'mature', 'the'}
_ROSE_AFTER = {'colored', 'coloured', 'corsage', 'petal', 'petals', 'garden', 'gardens', 'bush', 'bushes', 'hip', 'hips', 'scent', 'gold', 'incense', 'bouquet', 'se', 'thorn', 'thorns', 'bud'}
def pokename(raw):
    """A Pokémon name that is no ordinary word, left apart by joinnames.py because a hyphen or an apostrophe stands next to it (English
    cuts words at both): the name's token."""
    k = JN._SURE[LANG].get(raw) or (JN._SURE[LANG].get(raw[:-1]) if raw.endswith('s') and LANG != 'fr' else None)
    return JN._canon(k[0], k[1], LANG) if k else None
def byline(raw, flag, t, toks, i):
    """One spelling, two words: the dictionary form the line decides, or None."""
    en = _low(t.get('en'))
    if LANG == 'de':
        if raw in ('weiß', 'weiss'):
            if en: return 'weiß' if _WHITE.search(en) and not _KNOW.search(en) else 'wissen' if not _WHITE.search(en) else ('weiß' if flag & 1 else 'wissen')
            return 'weiß' if flag & 1 and i else 'wissen'
        if raw == 'geschickt': return 'geschickt' if en and _SKILL.search(en) else 'schicken'
        # (new, 12-27) Krieg (war) and krieg (get)
        if raw == 'krieg': return 'krieg' if re.search(r'\bwars?\b', en) or not en and flag & 1 and i else 'kriegen'
    if LANG == 'en' and raw == 'rose' and not flag & 1:
        prv = toks[i - 1][1] if i else ''; nxt = toks[i + 1][1] if i + 1 < len(toks) else ''
        return 'rose' if prv in _ROSE_BEFORE or nxt in _ROSE_AFTER else 'rise'
    if LANG == 'fr':
        if raw == 'nouvelles': return 'nouvelle' if re.search(r'\bnews\b', en) else 'nouveau'       # (new, 12-27) news, or new
        if raw in ('aura', 'auras'): return 'aura' if 'aura' in en else 'avoir'
        if raw == 'copieuse': return 'copieur' if 'copycat' in en else 'copieux'                    # (new, 12-27) la Copieuse, the Copycat
        if raw == 'donna': return 'donna' if 'nessa' in en or flag & 1 and i else 'donner'           # (new, 12-27) Donna, Nessa
        if raw in ('blanche', 'blanches'): return 'blanche' if 'whitney' in en or flag & 1 and raw == 'blanche' and not _WHITE.search(en) else 'blanc'
        if raw in ('élevé', 'élevée', 'élevés', 'élevées', 'elevé', 'elevée', 'elevés'): return 'élever' if en and not _HIGH.search(en) else 'élevé'
    return None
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
import spellings as SP, hyphens, twoforms as TF, notwords as NW, signs as SG
REPEATS = {}
SPLIT = collections.defaultdict(lambda: {'low': collections.Counter(), 'cap': collections.Counter()})
BYLINE = {'de': {'weiß', 'weiss', 'geschickt', 'krieg'}, 'en': {'rose'}, 'fr': {'nouvelles', 'copieuse', 'donna', 'aura', 'auras', 'blanche', 'blanches', 'élevé', 'élevée', 'élevés', 'élevées'}}[LANG] | TF.FORMS[LANG]
REF = SP.reference(LANG, vocab)
HY = hyphens.Hyphens(LANG, vocab, lem, (lambda w: SP.verb_pronoun(w, lem, REF)) if LANG == 'fr' else (lambda w: None))
CAPS_PL = re.compile(r'[A-ZÄÖÜ]{2,}s')
# (new, 12-29; user: "Yeah, we should split it here.") German writes a region's name and an ordinary word as one word with a hyphen (Hoenn-Region,
# Alola-Form, Galar-Champ) where English and French write two; the two count apart. Names of things (Schlotberg, Illumina-Galette) stay whole.
REGION = re.compile(r'(?:kanto|johto|hoenn|sinnoh|einall|kalos|alola|galar|hisui|paldea|kitakami)-[a-zäöüßé]+')
stats = collections.Counter()
for g in games:
    MS = C.messages(g)
    M = {m[0]: m[4] for m in MS}; mids = {m[0]: m[1] for m in MS}; del MS
    out = {}
    for uid, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
        toks = rec.get(LANG)
        if not toks: continue
        forms, fixes = [], {}
        dexmove = mids[uid] in DM
        digit = None; start = None
        two = any(x[1] in TF.FORMS[LANG] for x in toks)
        if two:
            start = TF.marks(LANG, unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(mids[uid], LANG, M[uid].get(LANG, '')))), LANG)), toks)
        if not dexmove and any(x[1] in DIG for x in toks):
            digit = after_digit(unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(mids[uid], LANG, M[uid].get(LANG, '')))), LANG)), toks)
        region = {}
        for i, (s, raw, pos, flag) in enumerate(toks):
            if pos:   # joined name, type compound or game term
                forms.append(raw); continue
            if LANG == 'de' and REGION.fullmatch(raw):      # (new, 12-29) Hoenn-Region: the word, and the region's name beside it (also)
                reg, rest = raw.split('-'); r2 = pokename(rest) if len(rest) >= 3 else None
                forms.append(r2 or lem(rest) or rest); region[i] = reg; fixes[i] = 'region'; continue
            nm = pokename(raw) if len(raw) >= 3 and '-' not in raw else None
            if nm: forms.append(nm); fixes[i] = 'name'; continue
            by = byline(raw, flag, M[uid], toks, i)
            if by is None and two: by = TF.decide(LANG, toks, i, start, M[uid])
            if by is not None:
                forms.append(by); fixes[i] = 'line'; continue
            if LANG == 'de' and raw == 'klauen' and cap.get(raw, 0) >= 0.5:
                L = 'klaue'; fixes[i] = 'klauen'
            elif s in ('S', 'AI') and (LANG, s) in (('de', 'S'), ('en', 'AI')) and not (i and toks[i - 1][0].isupper() and len(toks[i - 1][0]) > 1):
                L = raw                                                            # 2S, a floor (Stock), no 's; the AI, no form of be
            else:
                L = lem(raw)
                L = raw if L is None else L
                if LANG != 'en' and '-' in raw:
                    h = HY.lemma(raw)
                    if h != L: L = h; fixes[i] = 'hyphen'
                if CAPS_PL.fullmatch(s) and L == raw: L = raw[:-1]; fixes[i] = 'plural'     # APs, IDs, TRAINERs
                if flag & 2: fixes[i] = 'blasen'
            if L in RL:
                nw, fld, rx = RL[L]
                if re.search(rx, M[uid].get(fld, ''), re.I if fld == 'en' else 0): L = lem(nw) or nw if nw.isalpha() else nw; fixes[i] = 'remap'
            if dexmove:
                if L in FIX5 and raw in LF.FIX5_ONLY_FROM.get((LANG, L), {raw}):
                    nw = FIX5[L]
                    if nw is None: L = ''; fixes[i] = 'fix5-drop'
                    else: L = nw; fixes[i] = 'fix5'
            elif L in DIG and digit is not None and digit[i]:
                nw = DIG[L] if L != 'f' or 'degree' in _low(M[uid].get('en')) or '°' in M[uid].get('en', '') else L      # 10 degrees F; 1F is a floor
                if nw is None: L = ''; fixes[i] = 'fix5-drop'
                else: L = nw; fixes[i] = 'fix5'
            elif L in GEN and not lem.settled(raw) and raw not in LF.GENERAL_NOT_FROM.get((LANG, L), ()) and raw in LF.GENERAL_ONLY_FROM.get((LANG, L), {raw}):
                nw = GEN[L]
                if nw is None: L = ''; fixes[i] = 'fix5-drop'
                else: L = nw; fixes[i] = 'fix5'
            forms.append(L)
        also = dict(region)
        SP.apply(LANG, unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(mids[uid], LANG, M[uid].get(LANG, '')))), LANG)),
                 toks, forms, fixes, also, lem, REF)
        if HY.REP:
            for i, L in enumerate(forms):
                if L in HY.REP and not toks[i][2]: forms[i] = HY(L); fixes.setdefault(i, 'hyphen')
        SG.apply(LANG, unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(mids[uid], LANG, M[uid].get(LANG, '')))), LANG)), toks, forms, fixes, also, lem)
        rep = NW.apply(LANG, C.restored(mids[uid], LANG, M[uid].get(LANG, '')), toks, forms, fixes, also, lem)
        if rep: REPEATS[uid] = rep
        for c in fixes.values(): stats[c] += 1
        for i, t in enumerate(toks):
            if t[1] in BYLINE and not t[2] and forms[i]: SPLIT[t[1]]['cap' if t[3] & 1 else 'low'][forms[i]] += 1
        out[uid] = (forms, fixes, also)
    q = C.p('forms', LANG, f'{g}.pkl.gz')
    with gzip.open(q + '.tmp', 'wb', compresslevel=3) as fh: pickle.dump(out, fh, protocol=5)
    os.replace(q + '.tmp', q)
q = C.p('forms', LANG, '_map.pkl')
def final(w):
    """(new, 12-28) the usual form with the corrections of latin_fixes.GENERAL, as the loop above applies them: gone -> go, not gan. The map
    had left them out, so the other franchises' and the general corpus's gone counted apart from the games'."""
    L = HY.lemma(w)
    if L in GEN and GEN[L] and not lem.settled(w) and w not in LF.GENERAL_NOT_FROM.get((LANG, L), ()) and w in LF.GENERAL_ONLY_FROM.get((LANG, L), {w}): L = GEN[L]
    return HY(L)
with open(q + '.tmp', 'wb') as fh: pickle.dump({w: final(w) for w in vocab}, fh, protocol=5)
os.replace(q + '.tmp', q)
with open(C.p('forms', LANG, '_repeats.pkl'), 'wb') as fh: pickle.dump(REPEATS, fh, protocol=5)
with open(C.p('forms', LANG, '_split.pkl'), 'wb') as fh: pickle.dump({w: {k: dict(v) for k, v in x.items()} for w, x in SPLIT.items()}, fh, protocol=5)
print(LANG, 'not words', dict(NW.stats), 'signs', dict(SG.stats))
print(LANG, dict(stats), 'spellings with and without a hyphen joined', len(HY.REP), flush=True)
