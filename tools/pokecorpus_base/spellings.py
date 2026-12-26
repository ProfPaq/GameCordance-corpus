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
  when it would have no vowel (hmmm, zzz, grrr and shhh stay as written: onomatopoeia).
- dialect (English): -in' for -ing (somethin', lookin'; not Pokémon names such as GULPIN), 'em for them, ya for you, 'cause and cuz for because;
  German nich, nix, is, nen for nicht, nichts, ist, einen (not nen elided inside a word: verschied'nen); French p'tit, ptit for petit.
- fused (English): gonna, wanna, gotta, kinda, sorta, outta, lemme, gimme, dunno, c'mon, y'all count as their words
  (going to ...); the first word is the token's form, the others go in 'also'.
Reference vocabularies: English, the general corpus's word forms (general_corpus/word_forms_en.tsv.gz); French and
German, the general corpus's dictionary forms and the game text's own word forms."""
import re, os, csv, unicodedata
import config as C
from latin_fixes import NAMES
RUN = re.compile(r'([^\W\d_])\1\1+')
VOWEL = re.compile(r'[aeiouyàâäéèêëîïôöùûüÿæœ]')
APOS = "'’"
FUSED = {'gonna': ('going', 'to'), 'wanna': ('want', 'to'), 'gotta': ('got', 'to'), 'kinda': ('kind', 'of'),
         'sorta': ('sort', 'of'), 'outta': ('out', 'of'), 'lemme': ('let', 'me'), 'gimme': ('give', 'me'),
         'dunno': ('do', 'not', 'know')}
DIALECT = {'en': {'ya': 'you', 'cuz': 'because'}, 'de': {'nich': 'nicht', 'nix': 'nichts', 'is': 'ist', 'nen': 'einen'},
           'fr': {'ptit': 'petit', 'ptite': 'petit', 'ptits': 'petit', 'ptites': 'petit'}}
def reference(lang, game_vocab):
    ref = {}
    if lang == 'en':
        import gzip
        with gzip.open(os.path.join(C.GC, 'word_forms_en.tsv.gz'), 'rt', encoding='utf-8') as f:
            next(f)
            for line in f:
                w, n, c = line.rstrip('\n').split('\t'); ref[w] = int(n)
    else:
        for r in csv.DictReader(open(os.path.join(C.GC, f'general_corpus_{lang}.tsv'), encoding='utf-8'), delimiter='\t'):
            try: ref[r['word']] = max(ref.get(r['word'], 0), int(float(r['rate_per_million'] or 0) * 40))
            except ValueError: pass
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
        outs = [o + w[last:m.start()] + m.group(1) * k for o in outs for k in (1, 2)]
        last = m.end()
    return [o + w[last:] for o in outs]
def apply(lang, text, toks, forms, fixes, also, lem, ref):
    pos = positions(text, toks)
    def ch(k): return text[k] if 0 <= k < len(text) else ''
    n = len(toks)
    for i, (s, raw, p, flag) in enumerate(toks):
        if p or not forms[i]: continue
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
        if RUN.search(raw):
            best = max((c for c in candidates(raw) if c in ref and len(c) >= 2 and VOWEL.search(c)), key=lambda c: ref[c], default=None)
            if best and ref[best] >= 20 * ref.get(raw, 0):
                forms[i] = lem(best) or best; fixes[i] = 'drawn-out'; continue
        if lang == 'en':
            if raw.endswith('in') and raw not in NAMES['en'] and here and ch(here[1]) in APOS and not ch(here[1] + 1).isalpha() \
                    and ref.get(raw + 'g', 0) > 10 * ref.get(raw, 0):
                forms[i] = lem(raw + 'g') or raw + 'g'; fixes[i] = 'dialect'; continue
            if raw == 'em' and here and ch(here[0] - 1) in APOS:
                forms[i] = 'them'; fixes[i] = 'dialect'; continue
            if raw == 'cause' and here and ch(here[0] - 1) in APOS:
                forms[i] = 'because'; fixes[i] = 'dialect'; continue
            if raw == 'c' and here and ch(here[1]) in APOS and nxt and nxt[1] == 'mon' and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
                forms[i] = 'come'; fixes[i] = 'fused'; forms[i + 1] = 'on'; fixes[i + 1] = 'fused'; continue
            if raw == 'y' and here and ch(here[1]) in APOS and nxt and nxt[1] == 'all' and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
                forms[i] = 'you'; fixes[i] = 'fused'; continue
            if raw in FUSED:
                w = FUSED[raw]; forms[i] = lem(w[0]) or w[0]; also[i] = ' '.join(w[1:]); fixes[i] = 'fused'; continue
        if lang == 'fr' and raw == 'p' and here and ch(here[1]) in APOS and nxt and nxt[1] in ('tit', 'tite', 'tits', 'tites') \
                and pos[i + 1] and pos[i + 1][0] == here[1] + 1:
            forms[i] = 'petit'; fixes[i] = 'dialect'; forms[i + 1] = ''; fixes[i + 1] = 'dialect'; continue
        if raw in DIALECT.get(lang, {}):
            if raw == 'nen' and here and ch(here[0] - 1) in APOS and ch(here[0] - 2).isalpha(): continue   # verschied'nen
            forms[i] = lem(DIALECT[lang][raw]) or DIALECT[lang][raw]; fixes[i] = 'dialect'   # 12-26: the dictionary form (is -> ist -> sein)
