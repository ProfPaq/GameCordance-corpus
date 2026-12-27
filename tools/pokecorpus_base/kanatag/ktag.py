"""The words of a Japanese line: words written with kanji (or with letters, digits, signs) as the standard tokenizer reads
them, the kana between them by the kana tagger (kanatag.cpp; README.md), official names as spans the line search found."""
import ctypes, functools, os, pickle, re, sys, unicodedata
import fugashi, unidic_lite
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
import freq as F
KDIR = C.p('kanatag')
def iskata(c): return '\u30a1' <= c <= '\u30fa' or '\u30fc' <= c <= '\u30ff'
def iskana(c): return iskata(c) or '\u3041' <= c <= '\u3096'
def ISKANJI(c): return '\u4e00' <= c <= '\u9fff' or c in '々〆'
class Tagger:
    """kanatag.cpp, called through ctypes"""
    def __init__(s, d=KDIR):
        s.l = ctypes.CDLL(os.path.join(d, 'libkanatag.so'))
        s.l.kt_init(os.path.join(d, 'dict.tsv').encode(), (unidic_lite.DICDIR + '/matrix.bin').encode(), os.path.join(d, 'weights.bin').encode())
        s.b = ctypes.create_string_buffer(1 << 21)
    def __call__(s, text, after_space=(), forced=()):
        """text without spaces; positions that follow a space; forced words 'start,end,lc,rc,lemma'.
        -> [(start, end, lemma, pos1, pos2, lForm, origin, known)] or None"""
        r = s.l.kt_tag((text + '\t' + ' '.join(map(str, sorted(after_space))) + ('\t\t' + ' '.join(forced) if forced else '')).encode(), s.b, 1 << 21)
        if r < 0: return None
        return [(int(x[0]), int(x[1]), *x[2:]) for x in (l.split('\t') for l in s.b.value.decode().split('\n') if l)]
kt = std = IDS = None
def start():
    global kt, std, IDS
    if kt is None: kt = Tagger(); std = fugashi.Tagger(); IDS = pickle.load(open(os.path.join(KDIR, 'ids.pkl'), 'rb'))
def ids(w):
    f = w.feature; return IDS.get((w.surface, f.lemma, f.pos1, f.pos2, f.cForm)) or IDS.get((f.pos1, f.pos2), '5146,5146')
# a word spelled out in syllables (ヨ・カ・ン, ツ・ル・ギ・ノ・マ・イ, は・や・く) is one word
SPELLED = re.compile(r'(?<![\u3041-\u30ff])[\u3041-\u3096\u30a1-\u30fa]ー?(?:・[\u3041-\u3096\u30a1-\u30fa][ーッっ]?){2,}(?!・)')
bare = re.compile(r'[,\s]')
@functools.lru_cache(maxsize=100000)
def proper(run): return int(any(w.feature.pos2 == '固有名詞' for w in std(run)))
def number(w): return bool(re.fullmatch(r'[\d０-９.,]+', w))
def toks_ja_line(text, spans=()):
    """[(surface, dictionary form, part of speech, proper noun?)] of a cleaned line; spans: [(start, end, token, kind)]"""
    start()
    text = ''.join(' ' if c.isspace() else c for c in text)      # MeCab takes only the plain space for a space
    drop = {m.start() + k for m in SPELLED.finditer(text) for k, c in enumerate(m.group()) if c == '・'}
    ch, at, sp = [], [], []; where = {}
    for i, c in enumerate(text):
        if c.isspace(): sp.append(len(ch)); continue
        if i in drop: continue
        n = unicodedata.normalize('NFKC', c); where[i] = len(ch)
        ch.append('、' if c == '・' else n if len(n) == 1 and not n.isspace() else c); at.append(i)
    if not ch: return []
    forced, held, p = [], {}, 0
    for a, b, tok, kind in [*spans, (len(text), len(text), None, None)]:
        seg = ''.join('、' if c == '・' else c for k, c in enumerate(text[p:a], p) if k not in drop)
        q = p
        for w in std(seg):
            while text[q].isspace() or q in drop: q += 1
            x = q; n = len(w.surface); k = 0
            while k < n:                                   # the word's letters in the line (spelled-out words have dots between)
                if q not in drop: k += 1
                q += 1
            if all(iskana(c) for c in w.surface): continue
            s, e = where[x], where[q - 1] + 1
            f = w.feature                                  # read now: the tokenizer overwrites it with its next line
            held[s] = ('std', (w.surface, (f.lemma or w.surface).split('-')[0], f.pos1, int(f.pos2 == '固有名詞')))
            if any(ISKANJI(c) for c in w.surface):         # signs, digits and letters stand one by one, as in the training lines
                forced.append(f'{s},{e},{ids(w)},{bare.sub("", (w.feature.lemma or w.surface).split("-")[0]) or "x"}')
        if tok is not None:
            s = next((where[k] for k in range(a, b) if k in where), None)
            if s is None: p = b; continue
            e = max(where[k] for k in range(a, b) if k in where) + 1
            held[s] = ('name', (text[a:b], tok, kind, 0)); forced.append(f'{s},{e},5146,5146,{bare.sub("", tok)}')
        p = b
    r = kt(''.join(ch), sp, forced)
    if r is None: return None
    out = []
    for a, b, lemma, pos1, pos2, lform, origin, known in r:
        if a in held:
            how, w = held[a]
            if how == 'name': out.append(w); continue
            if w[2] in F.SKIP_POS_JA or number(w[1]) or not re.search(r'\w', w[0]): continue
            out.append(w); continue
        if pos1 in F.SKIP_POS_JA or not iskana(ch[a]): continue
        sf = ''.join(text[k] for k in range(at[a], at[b - 1] + 1) if k not in drop)
        if known == '0' and all(map(iskata, sf)):          # a katakana word UniDic has no entry for: as written
            sf = unicodedata.normalize('NFKC', sf); out.append((sf, sf, '複合', proper(sf))); continue
        out.append((sf, lemma, pos1, int(pos2 == '固有名詞')))
    return out
