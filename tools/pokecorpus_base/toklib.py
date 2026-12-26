"""Tokenizers of the PokéCorpus base (see tokenize_game.py)."""
import re, unicodedata
import config  # noqa: F401  (puts tools/keyness on the path)
import freq as F
# Gen 1-2 tile codes (\x60, \x6A ...) for graphics such as the title-screen copyright: not text, so they go before
# freq.clean (their letters would otherwise be read as words: x, A, F)
TILE = re.compile(r'\\x[0-9A-Fa-f]{2}')
# words in Japanese, Chinese or Korean script inside an English, French or German line (untranslated text): not words
# of that language, so not tokens of it
CJK = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]')
def preclean(t): return TILE.sub(' ', t or '')
# --- rebuild5.py, verbatim: line-break artefacts, hyphenated words, English Mega terms
_hre = re
_WORDH = _hre.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+|[^\W\d_]+")
_WORD_EN = _hre.compile(r"Mega-[^\W\d_]+|[^\W\d_]+")
_MEGA_EN = _hre.compile(r"\bMega(?:\s|\\[nrc])+(?=[A-Z])")
_CONJ = r'(?:und|oder|bis|sowie|bzw|als|noch|and|or|to|nor|et|ou|à)\b'
def prenorm(t, lang):
    if lang == 'ja': return t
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
tagger = None
def toks_ja(text):
    global tagger
    if tagger is None:
        import fugashi; tagger = fugashi.Tagger()
    text = F.clean(preclean(text))
    words = [w for w in tagger(text) if w.feature.pos1 not in F.SKIP_POS_JA or F.KATAKANA.fullmatch(w.surface)]
    out = []; i = 0
    while i < len(words):
        w = words[i]; f = w.feature; j = i + 1
        while j < len(words):
            g, prev = words[j], words[j - 1]
            if g.white_space: break
            if F.KATAKANA.fullmatch(prev.surface) and F.KATAKANA.fullmatch(g.surface): j += 1; continue
            break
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

