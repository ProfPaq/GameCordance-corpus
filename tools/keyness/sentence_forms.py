"""The words of a sentence with their dictionary forms, for text that has no translations beside it (the general corpus, other texts);
English, French and German. Made 2026-12-27.

    r = Reader('de')
    for form, start, end, raw, capital, how in r.read(sentence): ...

forms.py gives every spelling its usual form. This module decides what a single spelling cannot tell:
- spellings with two dictionary forms (left, parti, Kämpfe), by the words beside them: twoforms.py, french_readings.py and german_readings.py,
  the rules of the PokéCorpus base (branch pokecorpus-base, commit 4d73a73), with their lists in inputs/;
- function words that are ordinary words in some lines (the coal mine, the will to fight, le son d'une flûte): content_readings.py, called by
  twoforms.py. The ordinary word is written with its part of speech (mine/noun) and is not on the function-word list;
- the few that the base decides by the English line (lemmatize.py, byline()), here by the neighbours alone: rose; weiß, Krieg, liebe;
  aura, blanche, donna;
- words cut at an apostrophe. French elided words count under the full word (l' le, d' de, j' je, qu' que, s'il si il); aujourd'hui,
  presqu'île, chef-d'œuvre, hors-d'œuvre, main-d'œuvre, prud'homme are one word. English n't: don do, won will, shan shall; 'll will, 've
  have, 'm be ('s, 're, 'd, 't stay as they are cut); o'clock, ma'am one word. German 's is es, but not after a name (McDonald's);
- fused words: cannot (can, not), gonna, wanna, gotta, kinda, sorta, outta, lemme, gimme, dunno;
- French verb + pronoun (laisse-moi, dit-il, a-t-il) counts under the verb and the pronoun; noun + -ci or -là (jour-là) under the noun
  (rulebook 5.9a);
- abbreviations spelled like another word: a word written in capitals in a sentence that is not (the US, LED lamps, die TU), and Aids with a
  capital inside a sentence. In a sentence written in capitals (LET US GO) the usual form holds;
- participles that are part of a country's or an organisation's name: United (States), Vereinigte (Staaten), Vereinte (Nationen), Nations unies.
  They count apart from unite, vereinigen, vereinen, unir;
- French names with a hyphen whose last part has a capital (Haute-Vienne, Saint-Honoré, France-Presse) stay as they are written.
- abbreviations with full stops and signs that the pattern of a word cuts into letters, as the base counts them (signs.py there): K.O. ko, O.K. ok,
  °C celsius; English °F fahrenheit, Wi-Fi wifi, e-mail email, sci-fi scifi.
how: '' usual form; 'two' decided by the neighbours; 'abbr' an abbreviation; 'name' part of a name; 'cut', 'fused', 'split', 'ci', 'sign' for the rest.
"""
import csv
import os
import re
import forms as FM
import twoforms as TF

HERE = os.path.dirname(os.path.abspath(__file__))
APOS = "'’ʼ`´"
ABBR = {'en': {'us': 'us', 'aids': 'aids', 'led': 'led', 'als': 'als', 'aims': 'aims', 'sat': 'sat', 'ran': 'ran'},
        'fr': {'as': 'as', 'sa': 'sa', 'mit': 'mit', 'dut': 'dut', 'es': 'es', 'fis': 'fis', 'eu': 'eu', 'lu': 'lu'},
        'de': {'tu': 'tu', 'pa': 'pa', 'iss': 'iss', 'lag': 'lag', 'bs': 'bs', 'ls': 'ls', 'aids': 'aids'}}
UNITED_DE = {'vereinigte': 'vereinigt', 'vereinigten': 'vereinigt', 'vereinigter': 'vereinigt', 'vereinigtes': 'vereinigt', 'vereinigtem': 'vereinigt',
             'vereinte': 'vereint', 'vereinten': 'vereint', 'vereinter': 'vereint'}
UNIS_BEFORE = {'nations', 'états', 'etats', 'arabes', 'provinces', 'royaume', 'royaumes'}
# ---- English
NT = {'don': 'do', 'won': 'will', 'shan': 'shall', 'can': 'can', 'doesn': 'do', 'didn': 'do', 'isn': 'be', 'aren': 'be', 'wasn': 'be',
      'weren': 'be', 'hasn': 'have', 'haven': 'have', 'hadn': 'have', 'wouldn': 'would', 'couldn': 'could', 'shouldn': 'should',
      'mustn': 'must', 'mightn': 'might', 'needn': 'need', 'daren': 'dare', 'oughtn': 'ought'}
NT_ONLY = {'don': 'don', 'won': 'win', 'shan': 'shan', 'can': 'can', 'haven': 'haven'}     # without n't they are other words
CLITIC = {'ll': 'will', 've': 'have', 'm': 'be'}
FUSED = {'cannot': ('can', 'not'), 'gonna': ('go', 'to'), 'wanna': ('want', 'to'), 'gotta': ('get', 'to'), 'kinda': ('kind', 'of'),
         'sorta': ('sort', 'of'), 'outta': ('out', 'of'), 'lemme': ('let', 'me'), 'gimme': ('give', 'me'), 'dunno': ('do', 'not', 'know')}
ROSE_BEFORE = {'a', 'red', 'blue', 'white', 'pink', 'black', 'wild', 'golden', 'beautiful', 'single', 'mature', 'the'}
ROSE_ADJ = {'old', 'indian', 'english', 'damask', 'tea', 'moss', 'dog', 'every', 'each', 'this', 'my', 'your', 'dried', 'fresh', 'climbing', 'yellow',
            'tudor', 'dusty', 'pale', 'rambling', 'bourbon', 'persian', 'wilted', 'of'}       # before a mark or the end: old rose,
ROSE_AFTER = {'colored', 'coloured', 'corsage', 'petal', 'petals', 'garden', 'gardens', 'bush', 'bushes', 'hip', 'hips', 'scent', 'gold',
              'incense', 'bouquet', 'se', 'thorn', 'thorns', 'bud'}
# ---- French
ELIDED = {'l': 'le', 'd': 'de', 'j': 'je', 'm': 'me', 't': 'te', 's': 'se', 'c': 'ce', 'ç': 'ce', 'n': 'ne', 'qu': 'que', 'jusqu': 'jusque',
          'lorsqu': 'lorsque', 'puisqu': 'puisque', 'quoiqu': 'quoique', 'quelqu': 'quelque', 'presqu': 'presque'}
JOINED = {('aujourd', 'hui'): "aujourd'hui", ('presqu', 'île'): "presqu'île", ('presqu', 'ile'): "presqu'île", ('presqu', 'îles'): "presqu'île",
          ('prud', 'homme'): "prud'homme", ('prud', 'hommes'): "prud'homme"}
for _a in ('chef-d', 'chefs-d', 'hors-d', 'main-d'):
    for _b in ('œuvre', 'œuvres', 'oeuvre', 'oeuvres'):
        JOINED[_a, _b] = {'chefs-d': 'chef-d'}.get(_a, _a) + "'œuvre"
PRON = {'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles', 'moi', 'toi', 'lui', 'leur', 'le', 'la', 'les', 'y', 'en', 'ce', 'm', 't', 'l'}
WHOLE = {'rendez-vous', 'cessez-le-feu', 'laissez-passer', 'va-et-vient', 'couche-toi-là', 'sot-l-y-laisse', 'peut-être', 'suivez-moi-jeune-homme'}
CILA = re.compile(r'^([^-]+)-(?:ci|là)$')
CILA_WHOLE = {'celui', 'celle', 'ceux', 'celles', 'deux', 'trois', 'quatre', 'cinq', 'six', 'jusque', 'de', 'par', 'là', 'halte', 'hop', 'tope',
              'viens', 'agrou', 'groua', 'voi', 'zelui', 'moti'}
AURA_NOUN = {'une', 'cette', 'son', 'ses', 'leurs', 'quelle', 'mon', 'ton', 'aucune', 'forte', 'véritable'}
AURA_BEFORE_L = {'', 'de', 'à', 'dans', 'par', 'avec', 'sur', 'sous', 'pour', 'et', 'est', 'comme', 'sans', 'toute', 'voir', 'sentir'}     # de l'aura; il l'aura
BLANCHE_BEFORE = {'de', 'à', 'et', 'mme', 'madame', 'mademoiselle', 'sœur', 'reine', 'princesse', 'tante', 'avec', 'que', 'pour', 'par', 'chez', 'cousine'}
AURA_AFTER = {'de', 'd', 'du', 'des', 'que', 'qui'}
# ---- German
COLOUR = {'schwarz', 'rot', 'blau', 'grün', 'gelb', 'braun', 'grau', 'rosa', 'lila', 'gold', 'silber', 'orange', 'violett', 'beige', 'türkis', 'creme'}
WHITE_BEFORE = {'ganz', 'rein', 'strahlend', 'blendend', 'leuchtend', 'innen', 'außen', 'schneeweiß', 'fast', 'überwiegend', 'oberseits', 'unterseits', 'meist'}
WHITE_AFTER = {'gestrichen', 'lackiert', 'gekleidet', 'gefärbt', 'getüncht', 'bemalt', 'behaart', 'blühend', 'blühende', 'gestreift', 'gefliest', 'gedeckt',
               'gedeckte', 'gedeckten', 'gepudert', 'gepunktet', 'gerandet', 'umrandet', 'gefleckt', 'bis'}
WHITE_VERB = {'ist', 'sind', 'war', 'waren', 'bleibt', 'bleiben', 'wird', 'werden', 'in', 'wurden', 'wurde'}
WHITE_NOT = {'ich', 'er', 'sie', 'es', 'man', 'wer', 'jeder', 'niemand', 'keiner', 'gott', 'das', 'nicht', 'dass', 'daß', 'was', 'wie', 'ob', 'nichts', 'der', 'die'}
LIEBE_AFTER = {'ich', 'dich', 'sie', 'ihn', 'es', 'euch', 'diese', 'dieses', 'diesen', 'das', 'den', 'mein', 'meine', 'meinen', 'deine', 'deinen', 'alles',
               'nur', 'auch', 'nicht', 'an', 'und'}

# ---- signs and abbreviations of more than one piece (12-28; from signs.py of the PokéCorpus base; French K.-O. added)
_H = '[-\u2010\u2011]'
_SIGN = {'en': [(r'(?<!\w)K\.O\b', 'ko'), (r'(?<!\w)O\.K\b', 'ok'), (r'(?<!\w)A\.K\.A\b', 'aka'), (r'(?<!\w)A\.I\b', 'ai'), (r'(?<!\w)O\.T\b', 'ot'),
                (r'(?<=°)\s?C\b', 'celsius'), (r'(?<=°)\s?F\b', 'fahrenheit'), (rf'(?i)\bwi{_H}fi\b', 'wifi'), (rf'(?i)\be{_H}mails?\b', 'email'), (rf'(?i)\bsci{_H}fi\b', 'scifi')],
         'fr': [(r'(?<!\w)[Kk]\.[\s-]?[Oo]\b', 'ko'), (r'(?<!\w)O\.K\b', 'ok'), (r'(?<!\w)Q\.I\b', 'qi'), (r'(?<!\w)Q\.G\b', 'qg'), (r'(?<!\w)S\.O\.S\b', 'sos'),
                (r'(?<!\w)U\.V\b', 'uv'), (r'(?<!\w)V\.I\.P\b', 'vip'), (r'(?<!\w)I\.A\b', 'ia'), (r'(?<!\w)[Ss]\.[Vv]\.[Pp]\b', 'svp'), (r'(?<=°)\s?C\b', 'celsius')],
         'de': [(r'(?<!\w)[Kk]\.[\s-]?[Oo]\b', 'ko'), (r'(?<!\w)[Oo]\.[Kk]\b', 'ok'), (r'(?<=°)\s?C\b', 'celsius')]}
SIGN = {}
for _l, _v in _SIGN.items():
    SIGN[_l] = [(re.compile(r"(?<![^\W\d_]\.)" + a + r"(?!\.?\s?[^\W\d_]\.)" if a.startswith('(?<!') else a), w) for a, w in _v]      # not J.K.O., A.I.D.
MAYBE = re.compile(rf"°|(?<!\w)[^\W\d_]\.[\s-]?[^\W\d_]\b|(?i:\b(?:wi|e|sci){_H}(?:fi|mail))")


class Reader:
    def __init__(self, lang, forms=None, verbs=None):
        """forms: a forms.Forms object (default: the shared table and the lemmatizer)"""
        self.lang = lang
        self.F = forms or FM.Forms(lang)
        self.form = self.F.lemma
        self.wre = FM.word_re(lang)
        self.verbs = verbs or {}
        if lang == 'fr' and verbs is None:
            with open(os.path.join(HERE, 'fr_verb_forms.tsv'), encoding='utf-8') as f:
                self.verbs = {r['form']: r['verb'] for r in csv.DictReader(f, delimiter='\t')}
        two = TF.FORMS[lang]
        self.special = two | {'en': set(NT) | set(CLITIC) | set(FUSED) | {'o', 'ma', 'rose', 'dons', 'united'},
                              'fr': set(ELIDED) | {a for a, b in JOINED} | {'aura', 'auras', 'blanche', 'blanches', 'donna', 'unis', 'unies'},
                              'de': {'s', 'weiß', 'weiss', 'krieg', 'liebe'} | set(UNITED_DE)}[lang]
        self.abbr = ABBR[lang]
        self.special = self.special | set(self.abbr)
        self._split = {}

    # ---- French verb + pronoun: [(raw part, dictionary form)], or None
    def split(self, raw):
        if raw in self._split:
            return self._split[raw]
        r = None
        ps = raw.split('-')
        if raw not in WHOLE and len(ps) > 1:
            if raw == 'est-ce-que':
                r = [('est', 'être'), ('ce', 'ce'), ('que', 'que')]
            else:
                k = len(ps)
                while k > 1 and ps[k - 1] in PRON:
                    k -= 1
                if k == 1 and ps[0] in self.verbs:
                    v = 'être' if ps[0] == 'suis' and ps[1] == 'je' else self.verbs[ps[0]]
                    r = [(ps[0], v)]
                    for i, x in enumerate(ps[1:]):
                        if x == 't' and i < len(ps) - 2:          # a-t-il: the t is only a sound
                            continue
                        y = {'m': 'me', 't': 'te', 'l': 'le'}.get(x, x)
                        r.append((x, self.form(y) or y))
        self._split[raw] = r
        return r

    def read(self, s):
        """[(dictionary form or None, start, end, lower-cased word, capital, how)] of a sentence"""
        out = self._read(s)
        if not MAYBE.search(s):
            return out
        for rx, w in SIGN[self.lang]:
            for m in rx.finditer(s):
                a, b = m.start() + (len(m.group()) - len(m.group().lstrip())), m.end()
                k = [i for i, t in enumerate(out) if t[1] >= a and t[2] <= b and t[1] < t[2]]
                if k:
                    out[k[0]:k[-1] + 1] = [(w, a, b, s[a:b].lower(), s[a].isupper(), 'sign')]
        return out

    def _read(self, s):
        toks = [(m.group(), m.group().lower(), m.start(), m.end()) for m in self.wre.finditer(s)]
        sp, form = self.special, self.form
        if not any(t[1] in sp for t in toks) and not (self.lang == 'fr' and '-' in s):
            return [(form(raw), a, b, raw, g[0].isupper(), '') for g, raw, a, b in toks]
        out = {'en': self._en, 'fr': self._fr, 'de': self._de}[self.lang](s, toks)
        ab = self.abbr
        if any(t[1] in ab and t[0][1:] != t[1][1:] or t[1] == 'aids' for t in toks):
            long = [t for t in toks if len(t[0]) > 1]
            if 2 * sum(t[0].isupper() for t in long) <= len(long):
                for i, (f, a, b, raw, up, how) in enumerate(out):
                    if raw in ab and (s[a:b].isupper() or raw == 'aids' and up and a > 0):
                        out[i] = (ab[raw], a, b, raw, up, 'abbr')
        return out

    def _en(self, s, toks):
        out, n, form = [], len(toks), self.form
        T = [(g, raw, '', 0) for g, raw, a, b in toks]
        start = TF.marks('en', s, T)
        skip = False
        for i, (g, raw, a, b) in enumerate(toks):
            if skip:
                skip = False
                continue
            up = g[0].isupper()
            if raw not in self.special:
                out.append((form(raw), a, b, raw, up, ''))
                continue
            nxt = toks[i + 1] if i + 1 < n and b < len(s) and s[b] in APOS and toks[i + 1][2] == b + 1 else None
            if raw in NT:
                if nxt and nxt[1] == 't':
                    out.append((NT[raw], a, b, raw, up, 'cut'))
                else:
                    w = TF.decide('en', T, i, start) if raw in TF.FORMS['en'] else None          # a trash can
                    out.append((w or NT_ONLY.get(raw) or form(raw), a, b, raw, up, 'two' if w else ''))
            elif raw in CLITIC:
                cut = a > 1 and s[a - 1] in APOS and s[a - 2].isalpha()
                out.append((CLITIC[raw] if cut else raw, a, b, raw, up, 'cut' if cut else ''))
            elif raw in FUSED:
                ws = FUSED[raw]
                out.append((ws[0], a, b, raw, up, 'fused'))
                out += [(w, b, b, '', False, 'fused') for w in ws[1:]]
            elif raw in ('o', 'ma'):
                if nxt and (raw, nxt[1]) in (('o', 'clock'), ('ma', 'am')):
                    out.append((raw + "'" + nxt[1], a, nxt[3], raw + "'" + nxt[1], up, 'cut'))
                    skip = True
                else:
                    out.append((form(raw), a, b, raw, up, ''))
            elif raw == 'united':
                name = up and (i > 0 or i + 1 < n and toks[i + 1][0][0].isupper())
                out.append(('united' if name else form(raw), a, b, raw, up, 'name' if name else ''))
            elif raw == 'rose':
                p = toks[i - 1][1] if i else ''
                q = toks[i + 1][1] if i + 1 < n else ''
                end = not s[b:b + 1].strip() == '' or b >= len(s)
                flower = p in ROSE_BEFORE or q in ROSE_AFTER or up or end and p in ROSE_ADJ
                out.append(('rose' if flower else 'rise', a, b, raw, up, 'two'))
            else:
                w = TF.decide('en', T, i, start)
                out.append((w or form(raw), a, b, raw, up, 'two' if w else ''))
        return out

    def _fr(self, s, toks):
        form, sp = self.form, self.special
        T, O = [], []                         # T: the words as the neighbour rules read them; O: (form or None, start, end, raw, capital, how)
        n, i = len(toks), 0
        while i < n:
            g, raw, a, b = toks[i]
            up = g[0].isupper()
            i += 1
            if '-' in raw and (raw[-2:] != '-d'):
                vp = self.split(raw)
                if vp:
                    p = a
                    for k, (part, f) in enumerate(vp):
                        q = s.lower().find(part, p, b)
                        q = p if q < 0 else q
                        T.append((s[q:q + len(part)] or part, part, '', 0)); O.append((f, q, q + len(part), part, up and k == 0, 'split'))
                        p = q + len(part)
                    continue
                m = CILA.match(raw)
                if m and m.group(1) not in CILA_WHOLE and len(m.group(1)) > 1:
                    T.append((g, raw, '', 0)); O.append((form(m.group(1)), a, b, raw, up, 'ci'))
                    continue
                if raw not in self.F.table and g[g.rfind('-') + 1].isupper() and not g.isupper():
                    T.append((g, raw, '', 0)); O.append((raw, a, b, raw, up, 'name'))
                    continue
            elif raw in sp and b < len(s) and s[b] in APOS:
                nxt = toks[i] if i < n and toks[i][2] == b + 1 else None
                j = JOINED.get((raw, nxt[1])) if nxt else None
                if j:
                    T.append((s[a:nxt[3]], j, '', 0)); O.append((j, a, nxt[3], j, up, 'cut')); i += 1
                    continue
                if raw in ELIDED:
                    f = 'si' if raw == 's' and nxt and nxt[1] in ('il', 'ils') else ELIDED[raw]
                    T.append((g, raw, '', 0)); O.append((f, a, b, raw, up, 'cut'))
                    continue
            elif raw in ELIDED and len(raw) < 3:
                T.append((g, raw, '', 0)); O.append((raw, a, b, raw, up, ''))              # a letter: vitamine C, M. Dupont
                continue
            T.append((g, raw, '', 0)); O.append((None, a, b, raw, up, None))
        out, two = [], TF.FORMS['fr']
        marks = TF.marks('fr', s, T)
        for i, (f, a, b, raw, up, how) in enumerate(O):
            if how is not None:
                out.append((f, a, b, raw, up, how))
                continue
            w = None
            if raw in two:
                w = TF.decide('fr', T, i, marks)
            elif raw in ('aura', 'auras'):
                p, p2, q = T[i - 1][1] if i else '', T[i - 2][1] if i > 1 else '', T[i + 1][1] if i + 1 < len(T) else ''
                w = 'aura' if up and i or p in AURA_NOUN or p == 'd' or p == 'l' and (p2 in AURA_BEFORE_L or q in AURA_AFTER) else 'avoir'
            elif raw in ('blanche', 'blanches'):
                p = T[i - 1][1] if i else ''
                w = 'blanche' if raw == 'blanche' and up and (p in BLANCHE_BEFORE or i + 1 < len(T) and T[i + 1][0][:1].isupper() and p != 'maison') else 'blanc'
            elif raw == 'donna':
                w = 'donna' if up and i else 'donner'
            elif raw in ('unis', 'unies') and (up and i or i and T[i - 1][1] in UNIS_BEFORE):
                out.append(('uni', a, b, raw, up, 'name'))
                continue
            out.append((w or form(raw), a, b, raw, up, 'two' if w else ''))
        return out

    def _de(self, s, toks):
        out, n, form, two = [], len(toks), self.form, TF.FORMS['de']
        T = [(g, raw, '', 0) for g, raw, a, b in toks]
        start = TF.starts(s, T)
        for i, (g, raw, a, b) in enumerate(toks):
            up = g[0].isupper()
            if raw not in self.special:
                out.append((form(raw), a, b, raw, up, ''))
                continue
            p = toks[i - 1][1] if i else ''
            q = toks[i + 1][1] if i + 1 < n else ''
            Q = i + 1 < n and toks[i + 1][0][0].isupper()
            w = None
            if raw == 's':
                if a and s[a - 1] in APOS and not (i and toks[i - 1][3] == a - 1 and toks[i - 1][0][0].isupper() and not start[i - 1]):
                    w = 'es'
            elif raw in UNITED_DE and up and not g.isupper():
                out.append((UNITED_DE[raw], a, b, raw, up, 'name'))
                continue
            elif raw in two:
                w = TF.decide('de', T, i, start)
            elif len(g) > 1 and g.isupper():
                w = {'krieg': 'krieg', 'liebe': 'liebe'}.get(raw)
            elif raw in ('weiß', 'weiss'):
                p2, q2 = toks[i - 2][1] if i > 1 else '', toks[i + 2][1] if i + 2 < n else ''
                gap = s[toks[i - 1][3]:a] if i else '.'                       # ist weiß; not: wer es ist, weiß
                near = any(toks[j][1] in COLOUR for j in range(max(0, i - 4), min(n, i + 5)) if j != i) and p not in WHITE_NOT and q not in WHITE_NOT
                white = up and not start[i] or gap == ' ' and p in WHITE_VERB and q not in WHITE_NOT or near or p == 'auf' and p2 == 'schwarz' or p in COLOUR | WHITE_BEFORE or q in WHITE_AFTER or q == 'und' and q2 in COLOUR or p == 'und' and p2 in COLOUR
                w = 'weiß' if white else 'wissen'
            elif raw == 'krieg':
                w = 'kriegen' if not up or start[i] and q in TF.VERB_AFTER else 'krieg'
            elif raw == 'liebe':
                if up and not start[i]:
                    w = 'lieb' if p == 'hallo' and Q else 'lieben' if q in ('dich', 'deinen', 'deine') else 'liebe'
                elif 'ich' in (p, q) or q in LIEBE_AFTER and not up:
                    w = 'lieben'
                elif Q:
                    w = 'lieb'                                       # liebe Freunde, Liebe Gäste
                else:
                    w = 'liebe' if up else 'lieben'
            out.append((w or form(raw), a, b, raw, up, 'two' if w else ''))
        return out
