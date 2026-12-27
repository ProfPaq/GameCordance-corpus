"""Tokenizers of the PokéCorpus base (see tokenize_game.py)."""
import csv, os, re, unicodedata
import config  # noqa: F401  (puts tools/keyness on the path)
import freq as F
# Gen 1-2 tile codes (\x60, \x6A ...) for graphics such as the title-screen copyright: not text, so they go before
# freq.clean (their letters would otherwise be read as words: x, A, F)
TILE = re.compile(r'\\x[0-9A-Fa-f]{2}')
# --- (new, 12-26) codes freq.clean does not know, found by reading the words used only once in the franchise:
# - branches: the newer games print one of two or three texts that stand side by side in the file, by gender or number
#   ([VAR 1100(00FF,0403)]boygirl, [VAR 1101(00FD,0302)]isare; GENDBR and NUMBRNCH in PokéCorpus's names for the 3DS
#   games). The arguments after the first give the lengths, two per argument, low byte first. The first text is kept
#   (freq.clean keeps the singular of NUMBRNCH the same way) and stays joined to the letters around it: fort|e, Dresseu|r|se.
# - the file name in front of the first segment of a Colosseum or XD line (system_tool.fdat): freq.clean takes out
#   the later ones
# - \\f, \\e, \\t: page break and spacing codes (My Pokémon Ranch, Ruby and Sapphire); \\fBecause was read as fbecause
BRANCH = re.compile(r'\[VAR (?:11[0-9A-F]{2}|GENDBR|NUMBRNCH)\([0-9A-F]{4}((?:,[0-9A-F]{4})+)\)\]')
SEG0 = re.compile('^[^\U000F1000\U000F1001]*\U000F1001')
CTRL = re.compile(r'(?<!\\)\\[fet]')
# - {text_bcd hCoins, 2 | LEADING_ZEROES | LEFT_ALIGN}: a number printed from memory (Red, Blue, Yellow); freq.clean reads the
#   vertical bar as a word with its reading. &nbsp; and other HTML entities (Pokémon Sleep's news, UNITE)
BCD = re.compile(r'\{text_bcd[^}]*\}'); ENT = re.compile(r'&(?:nbsp|amp|lt|gt|quot|#\d+);')
def branches(t):
    if '[VAR ' not in t: return t
    out, pos = [], 0
    for m in BRANCH.finditer(t):
        if m.start() < pos: continue
        lens = []
        for a in m.group(1)[1:].split(','):
            v = int(a, 16); lens += [v & 255, v >> 8]
        out.append(t[pos:m.start()]); out.append(t[m.end():m.end() + lens[0]]); pos = m.end() + sum(lens)
    out.append(t[pos:])
    return ''.join(out)
# words in Japanese, Chinese or Korean script inside an English, French or German line (untranslated text): not words
# of that language, so not tokens of it
CJK = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]')
def preclean(t):
    t = t or ''
    if '\U000F1001' in t: t = SEG0.sub(' ', t)
    if '{text_bcd' in t: t = BCD.sub(' ', t)
    if '&' in t: t = ENT.sub(' ', t)
    return CTRL.sub(' ', TILE.sub(' ', branches(t)))
# --- rebuild5.py, verbatim: line-break artefacts, hyphenated words, English Mega terms
_hre = re
_WORDH = _hre.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+|[^\W\d_]+")
_WORD_EN = _hre.compile(r"Mega-[^\W\d_]+|[^\W\d_]+")
_MEGA_EN = _hre.compile(r"\bMega(?:\s|\\[nrc])+(?=[A-Z])")
_CONJ = r'(?:und|oder|bis|sowie|bzw|als|noch|and|or|to|nor|et|ou|à)\b'
# --- (new, 12-26) words cut at the end of a line, English and French (expe-/rience, redouta-/ble): joined where
# inputs/line_breaks.tsv says so. The table lists every pair of halves in the two files, with the decision: joined when
# the joined form is a word (wordfreq, or the games' own unbroken words) and the hyphenated one is not written without
# a break elsewhere (all-out, peut-être keep the hyphen). German needs no table: its lower-case halves always join.
_BRK = _hre.compile(r"([^\W\d_]+(?:-[^\W\d_]+)*)-\s+([^\W\d_]+(?:-[^\W\d_]+)*)")
_JOIN = {'en': set(), 'fr': set()}
for _r in csv.DictReader(open(os.path.join(config.HERE, 'inputs', 'line_breaks.tsv'), encoding='utf-8'), delimiter='\t'):
    if _r['decision'] == 'join': _JOIN[_r['lang']].add((_r['first'], _r['second']))
def rejoin(t, lang):
    if lang not in _JOIN or '-' not in t: return t
    def r(m):
        a, b = m.group(1), m.group(2)
        k = (a.lower().split('-')[-1], b.lower().split('-')[0]) if lang == 'en' else (a.lower(), b.lower())
        return a + b if k in _JOIN[lang] else m.group()
    while True:   # a word can be cut twice (supereffec-/tive)
        u = _BRK.sub(r, t)
        if u == t: return t
        t = u
def prenorm(t, lang):
    if lang == 'ja': return t
    t = rejoin(t, lang)
    t = _hre.sub(r'(\w)-@\s*(\w)', r'\1\2', t).replace('⒅', ' ')
    t = _hre.sub(r'(\w)-\s+(?!' + _CONJ + r')([A-ZÄÖÜÉÈ])', r'\1-\2', t)
    if lang == 'de': t = _hre.sub(r'([a-zäöüß])-\s+(?!' + _CONJ + r')([a-zäöüß])', r'\1\2', t)
    t = _hre.sub(r'([^\W\d_])-\s+(?!' + _CONJ + r')([a-zäöüßéèàâêîôûç])', r'\1-\2', t)
    return t
def toks_latin(text, lang):
    t = prenorm(F.clean(preclean(text)), lang)
    rx = _WORDH
    if lang == 'en': t = _MEGA_EN.sub('Mega-', t); rx = _WORD_EN
    out = []
    for m in rx.finditer(t):
        g = m.group()
        if CJK.search(g): continue
        if lang == 'de' and g == 'Blasen' and t[:m.start()].rstrip()[-1:] not in ('', '.', '!', '?', ':', '»', '«', '"'):
            out.append((g, 'blase', '', 2)); continue
        out.append((g, g.lower(), '', int(g[0].isupper())))
    return out
# --- freq.tokens_ja(text, tagger, 'lemma', 'katakana'), with each token's surface (as align_prep.tokens_ja_surf)
KANA_RUN = re.compile(r'[\u30a1-\u30fa\u30fc-\u30ff]+')   # katakana letters, without the middle dot
# (new, 12-26) a word spelled out in syllables (ヨ・カ・ン, ツ・ル・ギ・ノ・マ・イ, は・や・く) is one word
SPELLED = re.compile(r'(?<![\u3041-\u30ff])[\u3041-\u3096\u30a1-\u30fa]ー?(?:・[\u3041-\u3096\u30a1-\u30fa][ーッっ]?){2,}(?!・)')
# (new, 12-26) a word that ends inside hiragana cannot begin in the middle of a katakana word: カロスって was cut カロ + スって
# (掏って). The text is cut where the katakana ends; these words do begin there (ドデカい, マジムカつく, ヤバヤバい).
MIXED = {'でかい', '熱い', 'むかつく', 'やばい', '鋭い', 'びびる'}
tagger = None
def tag_ja(text):
    global tagger
    if tagger is None:
        import fugashi; tagger = fugashi.Tagger()
    text = SPELLED.sub(lambda m: m.group().replace('・', ''), text).replace('・', '、')   # the middle dot separates words
    words = list(tagger(text))
    ends = {m.end(): m.start() for m in KANA_RUN.finditer(text) if m.end() - m.start() > 1}
    p, cut = 0, []
    for w in words:
        k = text.find(w.surface, p); p = k + len(w.surface)
        for e in range(k + 1, p):
            if e in ends and ends[e] < k and (w.feature.lemma or '').split('-')[0] not in MIXED: cut.append(e)
    if not cut: return words
    parts = [text[a:b] for a, b in zip([0] + cut, cut + [len(text)])]
    return list(tagger(' '.join(parts)))
def toks_ja(text, spans=()):
    """(new, 12-26) Words written with kanji as the tokenizer reads them; the kana between them by the kana tagger
    (kanatag/), which knows the kana spelling of every word and has learned from the lines the games give both in kana and
    with kanji. spans: official names found in the line [(start, end, token, kind)], for a text that is already clean."""
    from kanatag import ktag
    if not spans: text = F.clean(preclean(text))
    r = ktag.toks_ja_line(text, spans)
    if r is not None: return r
    seq, i = [], 0                                     # no way through the line: the tokenizer alone, name by name
    for a, b, tok, kind in spans:
        seq += toks_ja_std(text[i:a]); seq.append((text[a:b], tok, kind, 0)); i = b
    return seq + toks_ja_std(text[i:])
def toks_ja_std(text):
    text = F.clean(preclean(text))
    out = []; words = tag_ja(text); n = len(words); i = 0
    while i < n:
        w = words[i]; f = w.feature; j = i + 1
        # (new, 12-26) a run of katakana is joined only over letters that stand next to each other in the text: not
        # across punctuation (マチス『オレンジバッジ was one word) nor across the middle dot, which separates words
        # (レストラン・ド・キワミ), marks an item of a list or stands in for an ellipsis (・・・ソンナ). freq.tokens_ja
        # drops the punctuation first.
        if KANA_RUN.fullmatch(w.surface):
            while j < n and not words[j].white_space and KANA_RUN.fullmatch(words[j].surface): j += 1
        if j - i > 1:
            part = words[i:j]
            sf = unicodedata.normalize('NFKC', ''.join(x.surface for x in part))
            out.append((sf, sf, '複合', int(any(x.feature.pos2 == '固有名詞' for x in part)))); i = j; continue
        i = j
        if f.pos1 in F.SKIP_POS_JA: continue
        lemma = (f.lemma or w.surface).split('-')[0]
        if re.fullmatch(r'[\d０-９.,]+', lemma): continue
        out.append((w.surface, lemma, f.pos1, int(f.pos2 == '固有名詞')))
    return out
# --- ko_prep.py: Kiwi, content words
KEEP = {'NNG': 0, 'NNP': 0, 'XR': 0, 'MAG': 0, 'SL': 0, 'VV': 1, 'VA': 1, 'VV-R': 1, 'VA-R': 1, 'VV-I': 1, 'VA-I': 1}
kiwi = None
def toks_ko(t):
    global kiwi
    if kiwi is None:
        from kiwipiepy import Kiwi; kiwi = Kiwi()
    t = re.sub(r'\s+', ' ', re.sub(r'<NEXT>|\\[nrc]|[\n\r@]|\[[^\]]*\]', ' ', preclean(t))).strip()
    return [(x.form, x.form + ('다' if KEEP[x.tag] else ''), x.tag, 0) for x in kiwi.tokenize(t) if x.tag in KEEP] if t else []

