"""Spellings counted under the word they stand for (step 1.7 of drafts/proposed-method.md; rulebook 5.9a, 12-08:
misspellings, dialect spellings and drawn-out words under the standard spelling, fused forms split into their words;
ain't and invented-language words stay as written). English, French, German; called by lemmatize.py on every line.
Japanese: UniDic already files drawn-out kana under the word (すごーい -> 凄い, ほんとー -> 本当), so nothing is added.
Rules (each sets the token's form and a fix code):
- stutter: a fragment repeated before the word it starts (W-w-what, I-I; French and German J-je, I-ich, Mo-Moment)
  counts as the word; in English, where the tokenizer cuts at the hyphen, the fragments are not counted. A word
  repeated whole (bye-bye, no-no, Ula'ula) is not a stutter, nor is a part inside a hyphenated word (one-on-one).
- drawn-out: a word with a letter written three times or more (whaaat, sooo, reeeaaally, trooop, gaaanz) counts under
  the spelling with each such run cut to one or two letters that the language uses most, when that spelling is used at
  least 20 times as often as the word as written; nothing changes when no such spelling is a word (Nassschweif), or
  when it would have no vowel (hmmm, zzz, grrr and shhh stay as written: onomatopoeia). A drawn-out z also stands for s
  (thizzz, wazzz, congratulationzzz), a drawn-out French accented vowel for the plain one (bôôônne, pâââarler).
- dialect (English): -in' for -ing (somethin', lookin'; not Pokémon names such as GULPIN), 'em for them, ya for you, 'cause and cuz for because;
  German nich, nix, is, nen for nicht, nichts, ist, einen (not nen elided inside a word: verschied'nen); French p'tit, ptit for petit.
- fused (English): gonna, wanna, gotta, kinda, sorta, outta, lemme, gimme, dunno, c'mon, y'all count as their words
  (going to ...); the first word is the token's form, the others go in 'also'.
(new, 12-26):
- words with an apostrophe (p'têt, l'aut' jour, steh'n, y'know, ma'am, aujourd'hui, Tranch'Herbe): apostrophes.py;
- a French or German word cut into syllables (fa-bu-leux, un-glaub-lich, arenalei-terin) counts as the word, when the spelling without the
  hyphens is used at least 20 times as often; a verbal tic hung on a French word goes (the Rotom phone's moti-, motis-, motism-;
  -huff, -han, -euh, -ponpon of single characters): motis-chance is chance;
- inputs/spelling_variants.tsv: misspellings, dialect and accent spellings (the French accent of Lamina, the cold-nosed, lisping and foreign
  speakers), child's speech, and fused forms without an apostrophe (oughta, haste), read by hand from the word forms of the counted text that
  no word list has; and fragments of damaged or cut words ("...et it be a kindhearted pers..."), which are not counted.
Reference vocabularies: the general corpus's word forms (general_corpus/word_forms_<lang>.tsv.gz), for French and German
with the game text's own."""
import re, os, csv, unicodedata
import config as C
from latin_fixes import NAMES
import apostrophes as AP
VAR = {}
for _r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'spelling_variants.tsv'), encoding='utf-8'), delimiter='\t'):
    VAR.setdefault(_r['lang'], {})[_r['written']] = (_r['counts_as'].split(), _r['kind'])
_APO = "'’ʼ`´"
_names = {}
def _fold(w): return ''.join(c for c in unicodedata.normalize('NFD', w) if not unicodedata.combining(c))
def official(lang, w):
    """The official-name token of a name written with an apostrophe (tranch'herbe -> tranch'herbe〈move〉), or None."""
    if lang not in _names:
        import joinnames as JN
        d = {}
        for key, ks in JN._lookup[lang].items():
            if any(a in key for a in _APO):
                k = min(ks, key=lambda x: (('move', 'item', 'ability', 'pokémon').index(x[0]), int(x[1])))
                x = re.sub('[' + _APO + ']', "'", key).replace('œ', 'oe'); d[x] = JN._canon(k[0], k[1], lang)
                d.setdefault(_fold(x), d[x])       # capitals without accents (COUD'KRANE)
        _names[lang] = d
    w = w.replace('œ', 'oe')
    return _names[lang].get(w) or (_names[lang].get(w[:-1]) if w.endswith('s') else None)
TIC = re.compile(r'^(?:moti|motis|motism|motismo|motisma)-(.+)$|^(.+)-(?:huff|han|euh|ponpon|popon)$')
RUN = re.compile(r'([^\W\d_])\1\1+')
VOWEL = re.compile(r'[aeiouyàâäéèêëîïôöùûüÿæœ]')
APOS = "'’"
FUSED = {'gonna': ('going', 'to'), 'wanna': ('want', 'to'), 'gotta': ('got', 'to'), 'kinda': ('kind', 'of'),
         'sorta': ('sort', 'of'), 'outta': ('out', 'of'), 'lemme': ('let', 'me'), 'gimme': ('give', 'me'),
         'dunno': ('do', 'not', 'know')}
DIALECT = {'en': {'ya': 'you', 'cuz': 'because'}, 'de': {'nich': 'nicht', 'nix': 'nichts', 'is': 'ist', 'nen': 'einen'},
           'fr': {'ptit': 'petit', 'ptite': 'petit', 'ptits': 'petit', 'ptites': 'petit'}}
# French verb + pronoun (laisse-moi, dis-tu, a-t-il, va-t'en): two words that grammar joins with a hyphen, counted under the verb and under
# each pronoun (rulebook 5.9a; user, 12-26: "Agreed."). Every other hyphenated French word counts whole (12-20).
SPLIT_VERB_PRONOUN = True
_PRON = {'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles', 'moi', 'toi', 'lui', 'leur', 'le', 'la', 'les', 'y', 'en', 'ce', 'm', 't', 'l'}
_WHOLE_FR = {'rendez-vous', 'cessez-le-feu', 'laissez-passer', 'va-et-vient', 'couche-toi-là', 'sot-l-y-laisse', 'peut-être', 'suivez-moi-jeune-homme'}
_VERB = {r['form']: r['verb'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'fr_verb_forms.tsv'), encoding='utf-8'), delimiter='\t')}
# (new, 12-27) the same forms written as they are spoken: achève-moiii, accroche-toué, Passe-me; p-pardonne-moi; with ça; est-ce-que; and
# verbs Lefff does not have
_PRON_AS = (re.compile(r'^(?:moii+|moué|moâ+|môa|moa|me)$'), 'moi'), (re.compile(r'^(?:toii+|toué|toâ+|tôa)$'), 'toi')
_VERB_MORE = {'règlerez': 'régler', 'trompé': 'tromper', 'prévieeens': 'prévenir', 'esbigne': 'esbigner', 'néantisez': 'néantiser', 'indiffère': 'indifférer', 'risqué': 'risquer', 'possèderais': 'posséder'}
# French noun + -ci or -là (jour-là, that day; fois-ci, this time) counts under the noun (rulebook 5.9a; user, 12-27: "Yes to all."). Left whole:
# pronouns (celui-ci), number words (deux-là), adverbs (jusque-là, par-ci), interjections (halte-là), a verb (viens-là) and cries (agrou-ci).
_CILA = re.compile(r'^([^-]+)-(?:ci|là)$')
_CILA_WHOLE = {'celui', 'celle', 'ceux', 'celles', 'deux', 'trois', 'quatre', 'cinq', 'six', 'jusque', 'de', 'par', 'là', 'halte', 'hop', 'tope', 'viens', 'agrou', 'groua', 'voi', 'zelui', 'moti'}
def verb_pronoun(raw, lem, ref):
    """[verb, pronoun, ...] of a French verb with its pronouns, or None. The verbs of the first parts: inputs/fr_verb_forms.tsv (Lefff 3.4)."""
    if raw in _WHOLE_FR: return None
    if raw == 'est-ce-que': return ['être', 'ce', 'que']
    ps = raw.split('-')
    while len(ps) > 2 and ps[1].startswith(ps[0]) and len(ps[0]) < 3 and ps[0] != ps[1]: ps = ps[1:]      # a stutter before it
    if len(ps) > 1 and ps[0] in _VERB and ps[0] not in ('ai', 'a', 'as'):
        for i in range(1, len(ps)):
            for rx, x in _PRON_AS:
                if rx.match(ps[i]): ps[i] = x
        if ps[-1] == 'ça' and len(ps) == 2: return [_VERB[ps[0]], lem('ça') or 'ça']
    if ps[0] in _VERB_MORE and all(x in _PRON for x in ps[1:]): return [_VERB_MORE[ps[0]]] + [lem(x) or x for x in ps[1:] if x != 't']
    k = len(ps)
    while k > 1 and ps[k - 1] in _PRON: k -= 1
    if k != 1 or len(ps) < 2 or ps[0] not in _VERB: return None
    v = 'être' if ps[0] == 'suis' and ps[1] == 'je' else _VERB[ps[0]]
    return [v] + [lem({'m': 'me', 't': 'te', 'l': 'le'}.get(x, x)) or x for i, x in enumerate(ps[1:]) if x != 't' or i == len(ps) - 2]
def reference(lang, game_vocab):
    """Uses of a word form: the general corpus's word forms; French and German also the game text's own ((new, 12-26): all three
    languages from word_forms_<lang>.tsv.gz, which the general corpus has for French and German too)."""
    import gzip
    ref = {}
    with gzip.open(os.path.join(C.GC, f'word_forms_{lang}.tsv.gz'), 'rt', encoding='utf-8') as f:
        next(f)
        for line in f:
            w, n, c = line.rstrip('\n').split('\t'); ref[w] = int(n)
    if lang != 'en':
        for w, n in game_vocab.items():
            if not RUN.search(w): ref[w] = ref.get(w, 0) + n
    return ref
def positions(text, toks):
    out, pos = [], 0
    for s, raw, p, flag in toks:
        k = text.find(s, pos)
        if k < 0: out.append(None); continue
        out.append((k, k + len(s))); pos = k + len(s)
    return out
def candidates(w):
    runs = list(RUN.finditer(w))[:4]
    outs = ['']
    last = 0
    for m in runs:
        reps = [m.group(1), m.group(1) * 2] + (['s', 'ss'] if m.group(1) == 'z' else [])      # thizzz, congratulationzzz: s drawn out
        if m.group(1) in 'âôûîêéè': reps.append(_fold(m.group(1)))                            # French pââârler, bôôônne
        outs = [o + w[last:m.start()] + x for o in outs for x in reps]
        last = m.end()
    return [o + w[last:] for o in outs]
def syllables(parts, ref):
    """The word an English hyphenated string spells out or draws out (PER-FECT, im-por-tant, ri-i-ight, mo-o-o-oney), or None: one of its
    parts is no word (hardly used next to the whole word), and no part of four letters or more is about as common as the whole."""
    j = ''.join(parts)
    if len(j) < 4: return None
    if RUN.search(j):                    # so-o-o, ri-i-ight
        b = max((c for c in candidates(j) if ref.get(c, 0) >= 100 and VOWEL.search(c)), key=lambda c: ref[c], default=None)
        if b and ref[b] >= 20 * ref.get(j, 0): j = b
    if ref.get(j, 0) < 50 or len(j) < 2: return None
    r = ref[j]
    if any(len(x) >= 4 and ref.get(x, 0) >= .5 * r for x in parts): return None
    return j if any((len(x) >= 2 and ref.get(x, 0) < .1 * r) or (len(x) == 1 and 0 < i < len(parts) - 1) for i, x in enumerate(parts)) and VOWEL.search(j) else None
def apply(lang, text, toks, forms, fixes, also, lem, ref):
    pos = positions(text, toks)
    def ch(k): return text[k] if 0 <= k < len(text) else ''
    n = len(toks)
    done = set()
    if lang == 'en' and '-' in text:     # words spelled out in syllables
        i = 0
        while i < n:
            j = i
            while j + 1 < n and pos[j] and pos[j + 1] and not toks[j][2] and not toks[j + 1][2] and pos[j + 1][0] == pos[j][1] + 1 and ch(pos[j][1]) == '-': j += 1
            if j > i:
                parts = [toks[k][1] for k in range(i, j + 1)]
                w = syllables(parts, ref) if not all(parts[k + 1].startswith(parts[k]) for k in range(len(parts) - 1)) else None   # W-w-what is a stutter
                if w:
                    forms[i] = lem(w) or w; fixes[i] = 'syllables'; done.update(range(i, j + 1))
                    for k in range(i + 1, j + 1): forms[k] = ''; fixes[k] = 'syllables'
            i = j + 1
    if any(a in text for a in _APO):     # runs of tokens joined by apostrophes
        known = lambda w: ref.get(w, 0) >= 10
        name = lambda w: official(lang, w)
        i = 0
        while i < n:
            if toks[i][2] or not pos[i]: i += 1; continue
            j = i
            while j + 1 < n and not toks[j + 1][2] and pos[j + 1] and pos[j + 1][0] == pos[j][1] + 1 and ch(pos[j][1]) in _APO: j += 1
            lead = pos[i][0] > 0 and ch(pos[i][0] - 1) in _APO and not ch(pos[i][0] - 2).isalpha()
            trail = pos[j][1] < len(text) and ch(pos[j][1]) in _APO and not ch(pos[j][1] + 1).isalpha()
            if j > i or lead or trail:
                for k, r in enumerate(AP.resolve(lang, [toks[k][1] for k in range(i, j + 1)], lead, trail, lem, known, name)):
                    if r is None: continue
                    forms[i + k], more, fixes[i + k] = r[0], r[1], r[2]; done.add(i + k)
                    if lang == 'fr' and '-' in (r[0] or '') and not more:          # r'garde-moi: regarder and moi
                        vp = verb_pronoun(r[0], lem, ref)
                        if vp: forms[i + k], more = vp[0], ' '.join(vp[1:])
                    if more: also[i + k] = more
            i = j + 1
    for i, (s, raw, p, flag) in enumerate(toks):
        if p or not forms[i] or i in done: continue
        nxt = toks[i + 1] if i + 1 < n else None
        here = pos[i]
        if lang == 'en' and here and nxt and ch(here[1]) == '-' and pos[i + 1] and pos[i + 1][0] == here[1] + 1 \
                and not (ch(here[0] - 1) == '-' and fixes.get(i - 1) != 'stutter'):   # one-on-one is no stutter
            a, b = raw, nxt[1]
            if b.startswith(a) and (len(a) < len(b) or len(a) == 1) and not nxt[2]:
                forms[i] = ''; fixes[i] = 'stutter'; continue
        if lang in ('fr', 'de') and '-' in raw:
            parts = raw.split('-'); last = parts[-1]
            if last and all(x and last.startswith(x) and (len(x) < len(last) or len(x) == 1) for x in parts[:-1]):
                forms[i] = lem(last) or last; fixes[i] = 'stutter'; continue
        if lang == 'fr' and '-' in raw:
            m = _CILA.match(raw)
            if m and m.group(1) not in _CILA_WHOLE and len(m.group(1)) > 1:
                forms[i] = lem(m.group(1)) or m.group(1); fixes[i] = 'noun+ci/là'; continue
        if lang in ('fr', 'de') and '-' in raw and raw not in VAR.get(lang, {}):
            j = raw.replace('-', ''); parts = raw.split('-')
            vp = verb_pronoun(raw, lem, ref) if lang == 'fr' else None
            if vp and SPLIT_VERB_PRONOUN:
                forms[i] = vp[0]; also[i] = ' '.join(vp[1:]); fixes[i] = 'verb+pronoun'; continue
            if not vp and (len(parts[-1]) > 1 or all(len(x) == 1 for x in parts)) and ref.get(j, 0) >= max(10, 20 * ref.get(raw, 0)) and len(j) >= 4:
                forms[i] = lem(j) or j; fixes[i] = 'syllables'; continue
            if lang == 'fr':
                m = TIC.match(raw); b = m and (m.group(1) or m.group(2))
                if b and ref.get(b.rsplit('-', 1)[-1], 0) >= 10: forms[i] = lem(b) or b; fixes[i] = 'tic'; continue
        if RUN.search(raw):
            best = max((c for c in candidates(raw) if c in ref and len(c) >= 2 and VOWEL.search(c)), key=lambda c: ref[c], default=None)
            if best and ref[best] >= 20 * ref.get(raw, 0):
                if lang == 'en' and best in FUSED:                        # kiiinda: kind and of
                    w = FUSED[best]; forms[i] = lem(w[0]) or w[0]; also[i] = ' '.join(lem(x) or x for x in w[1:]); fixes[i] = 'fused'; continue
                forms[i] = lem(best) or best; fixes[i] = 'drawn-out'; continue
        if lang == 'en':
            if raw.endswith('in') and raw not in NAMES['en'] and here and ch(here[1]) in APOS and not ch(here[1] + 1).isalpha() \
                    and (ref.get(raw + 'g', 0) > 10 * ref.get(raw, 0) or len(raw) > 5 and ref.get(raw, 0) < 50 and
                         any(ref.get(x, 0) >= 50 for x in (raw[:-2], raw[:-2] + 'e', raw[:-3] if raw[-3] == raw[-4] else ''))):
                forms[i] = lem(raw + 'g') or raw + 'g'; fixes[i] = 'dialect'; continue
            if raw == 'em' and here and ch(here[0] - 1) in APOS:
                forms[i] = lem('them') or 'them'; fixes[i] = 'dialect'; continue
            if raw == 'cause' and here and ch(here[0] - 1) in APOS:
                forms[i] = 'because'; fixes[i] = 'dialect'; continue
            if raw == 'c' and here and ch(here[1]) in APOS and nxt and nxt[1] == 'mon' and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
                forms[i] = 'come'; fixes[i] = 'fused'; forms[i + 1] = 'on'; fixes[i + 1] = 'fused'; continue
            if raw == 'y' and here and ch(here[1]) in APOS and nxt and nxt[1] == 'all' and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
                forms[i] = 'you'; fixes[i] = 'fused'; continue
            if raw in FUSED:
                w = FUSED[raw]; forms[i] = lem(w[0]) or w[0]; also[i] = ' '.join(lem(x) or x for x in w[1:]); fixes[i] = 'fused'; continue
        if lang == 'fr' and raw == 'p' and here and ch(here[1]) in APOS and nxt and nxt[1] in ('tit', 'tite', 'tits', 'tites') \
                and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
            forms[i] = 'petit'; fixes[i] = 'dialect'; forms[i + 1] = ''; fixes[i + 1] = 'dialect'; continue
        if raw in VAR.get(lang, {}):
            ws, kind = VAR[lang][raw]
            if not ws: forms[i] = ''; fixes[i] = 'fragment'; continue
            f = [lem(w) or w for w in ws]; forms[i] = f[0]; fixes[i] = kind
            if f[1:]: also[i] = ' '.join(f[1:])
            continue
        if raw in DIALECT.get(lang, {}):
            if raw == 'nen' and here and ch(here[0] - 1) in APOS and ch(here[0] - 2).isalpha(): continue   # verschied'nen
            forms[i] = lem(DIALECT[lang][raw]) or DIALECT[lang][raw]; fixes[i] = 'dialect'   # 12-26: the dictionary form (is -> ist -> sein)
