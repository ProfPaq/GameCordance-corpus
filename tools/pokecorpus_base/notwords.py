"""Tokens that are no words of their message (new, 12-27).

Found by three checks of the counted text: words that hardly ever stand apart (Text icon), Latin words that stand alike in all four
versions of a line, and words that touch a character of a code in the file (%ls).

repeat  One message ID of XD (and a few of Colosseum and TCG Pocket) holds the same line from several of the game's files, one after
        the other (pocket_menu.fdat, pocket_menu_00000002.fdat ...): 740 English messages, 383 of them with the line twelve times.
        The first is counted; a later one only when it is another text (less than 80 % of the words of the larger one shared).
        fold_align.py moves the links of a repeated word to the word it repeats.
code    The names of pictures and place-holders that stand in the file as plain letters: [VAR BD0A(000A)]Text_icon1 in Legends: Z-A
        (the mark over a speaker), [VAR BD0A(0002)]ZL (a button), %ls and %04d in My Pokémon Ranch; and XX where a text blanks out a
        date (Looker's journal: the XXth day of the XXth month).
whole   P★DA (Colosseum, XD; P★AD in the French versions) is one word, not p + da.

apply(lang, text, toks, forms, fixes, also, words) changes forms and fixes in place and returns {token: the token it repeats, or None}."""
import re, unicodedata, collections, difflib
import freq as Fq
from toklib import prenorm, preclean
SEP, NAME = '\U000F1000', '\U000F1001'
ICON = re.compile(r'\[VAR BD0A\(([0-9A-F]{4})\)\]')
HOLD = re.compile(r'[%$]-?[0-9.]*(ls|lc|d|s|u)(?![A-Za-zÀ-ÿ])')
BLANK = re.compile(r'X{2,}(?:th|e|ème)?$')
LET = re.compile(r'[^\W\d_]')
stats = collections.Counter()
def _hira(s): return ''.join(chr(ord(c) - 96) if '\u30a1' <= c <= '\u30f6' else c for c in s)
def _fold(s): return _hira(unicodedata.normalize('NFKC', s)).lower()
def segments(lang, text, surfaces):
    """the segment each token stands in, or None when the text cannot be followed"""
    cl = []
    for p in text.split(SEP):
        p = p.split(NAME, 1)[1] if NAME in p else p
        cl.append(re.sub(r'\s+', '', _fold(prenorm(Fq.clean(preclean(p)), lang))))
    out, k, pos = [], 0, 0
    for s in surfaces:
        f = re.sub(r'\s+', '', _fold(s or ''))
        if not f: out.append(k); continue
        a = cl[k].find(f, pos)
        while a < 0 or (k + 1 < len(cl) and a > pos and len(LET.findall(cl[k][pos:a])) > 6):
            if k + 1 >= len(cl): break
            if LET.search(cl[k][pos:]) and a < 0 and len(LET.findall(cl[k][pos:])) > 6: return None      # letters left that no token took
            k += 1; pos = 0; a = cl[k].find(f)
        if a < 0: return None
        out.append(k); pos = a + len(f)
    return out
def repeats(lang, text, toks):
    """{token: the token it repeats, or None}"""
    sg = segments(lang, text, [t[0] for t in toks])
    if sg is None: stats['repeat: text not followed'] += 1; return {}
    by = collections.defaultdict(list)
    for i, k in enumerate(sg): by[k].append(i)
    kept, out = [], {}
    for k in sorted(by):
        w = [_fold(toks[i][0]) for i in by[k]]; hit = None
        for o, ow in kept:
            if len(set(w) & set(ow)) / max(len(set(w)), len(set(ow))) >= 0.8: hit = (o, ow); break
        if hit is None: kept.append((by[k], w)); continue
        o, ow = hit
        m = {}
        for a, b, n in difflib.SequenceMatcher(None, ow, w, autojunk=False).get_matching_blocks():
            for x in range(n): m[b + x] = o[a + x]
        for j, i in enumerate(by[k]): out[i] = m.get(j)
    return out
def codes(text, toks):
    """the tokens that are names of pictures and place-holders"""
    want = []
    for m in ICON.finditer(text): want.append((m.start(), re.findall('[A-Za-z]+', text[m.end():m.end() + int(m.group(1), 16)])))
    for m in HOLD.finditer(text): want.append((m.start(), [m.group(1)]))
    out, p = [], 0
    for _, ps in sorted(want):
        for i in range(p, len(toks) - len(ps) + 1):
            if all((toks[i + x][0] or '') == ps[x] or x == 0 and (toks[i][0] or '').startswith(ps[0] + '-') for x in range(len(ps))):
                out += range(i, i + len(ps)); p = i + len(ps); break
    return out
def apply(lang, text, toks, forms, fixes, also, lem=None):
    if not text: return {}
    if '[VAR BD0A' in text or '%' in text or '$' in text:
        for i in codes(text, toks):
            s = toks[i][0]
            if '-' in s and lem:                       # %ls-Ranch: the rest of the word counts
                r = s.split('-', 1)[1].lower(); forms[i] = lem(r) or r
            else: forms[i] = ''
            fixes[i] = 'code'; also.pop(i, None); stats['code'] += 1
    if 'XX' in text:
        for i, t in enumerate(toks):
            if t[0] and BLANK.match(t[0]) and forms[i]: forms[i] = ''; fixes[i] = 'code'; also.pop(i, None); stats['code'] += 1
    if '★' in text and ('P★' in text or 'Ｐ★' in text):
        for i in range(len(toks) - 1):
            a, b = toks[i][0], toks[i + 1][0]
            if a in ('P', 'Ｐ') and b and re.match(r'(DA|AD|ＤＡ)(-|$)', b):
                w = 'P★' + unicodedata.normalize('NFKC', b)[:2]
                forms[i] = w if lang == 'ja' else w.lower(); forms[i + 1] = ''
                if '-' in b and lem: r = b.split('-', 1)[1].lower(); forms[i + 1] = lem(r) or r       # P★DA-Mail
                fixes[i] = fixes[i + 1] = 'whole'; also.pop(i, None); also.pop(i + 1, None); stats['whole'] += 1
    if SEP not in text: return {}
    rep = repeats(lang, text, toks)
    for i in rep: forms[i] = ''; fixes[i] = 'repeat'; also.pop(i, None); stats['repeat'] += 1
    return rep
