"""Dictionary forms for English, French and German: one table and one piece of code for game text and for the general corpus.

Made 2026-12-24 from the type keyness builders; rewritten 2026-12-27. Until then an inflected form that the lemmatizer left
alone lost its ending when the stem was a word of the text being counted, and German -t became -en. That gave German mit under
"mien", Stadt under "staden", and the same spelling different forms in different texts. The rule is gone. Japanese does not go
through this module: both sides count it with tokens_ja() in freq.py (--compounds katakana).

How a word gets its dictionary form
1. word_forms_<lang>.tsv, beside this file: the agreed form of every spelling that the lemmatizer gets wrong or that depends on
   capitals. It covers the word forms of the general corpus (5 uses or more) and of PokéCorpus. The column "from" says where a form
   comes from: game (the PokéCorpus base, branch pokecorpus-base, inputs/word_forms_<lang>.tsv and the rules behind it), rule (the
   same rules, run on the general corpus's words), old (a spelling of before 1901 or 1835: Theil, avoit), drawn (sooo), hand (read
   by hand for the general corpus).
2. A French or German hyphenated word is one word; its form is taken from its last part (sous-fifres -> sous-fifre).
3. Any other word: simplemma, with the corrections SURFACE_FIX and LEMMA_FIX. German: a word mostly written with a capital is
   lemmatized as a noun, and keeps its own form when the lemmatizer would turn it into a word that is mostly written lowercase
   (Futter -> futtern) or into a form in -en that the text never uses (Art -> aren).
So a spelling that either corpus has gets one form, whatever text it stands in. Spellings with two dictionary forms (left: leave, or
the direction) are decided by the words beside them: sentence_forms.py and twoforms.py.

Words are lower-cased. English: runs of letters (a hyphen or apostrophe ends a word). French and German: hyphenated words whole.

Use
    f = Forms('de', cap_share=..., vocab=...)      # the two tables of the text are only used for step 3
    for surface, capital in words(text, 'de'):
        form = f.lemma(surface)          # None: not counted
"""
import csv
import os
import re
import simplemma

HERE = os.path.dirname(os.path.abspath(__file__))
WORD_PLAIN = re.compile(r"[^\W\d_]+")
WORD_HYPHEN = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)+|[^\W\d_]+")


def word_re(lang):
    return WORD_PLAIN if lang == "en" else WORD_HYPHEN


def words(text, lang):
    """Yield (lower-cased word, written with a capital) for a text in English, French or German."""
    for m in word_re(lang).finditer(text):
        g = m.group()
        yield g.lower(), g[0].isupper()


# word form -> dictionary form, before the lemmatizer (true of the language, not of one game)
SURFACE_FIX = {
    "en": {"singing": "sing", "singed": "singe", "unguarded": "unguarded", "guarded": "guard", "guarding": "guard",
           "drenched": "drench", "drenches": "drench", "attached": "attach", "attaches": "attach", "eaves": "eaves"},
    "fr": {},
    "de": {"urzeitlichen": "urzeitlich", "urzeitliche": "urzeitlich", "urzeitlicher": "urzeitlich",
           "jene": "jener", "jenen": "jener", "jenem": "jener", "jenes": "jener", "jener": "jener",
           "dehn": "dehnen", "dehnen": "dehnen", "dehnt": "dehnen",
           # defix.py SURF
           "dunkeln": "dunkel", "rinde": "rinde", "beutel": "beutel", "laut": "laut", "ausstoßen": "ausstoßen",
           "lösch": "löschen", "stählen": "stählen", "stähle": "stählen", "spannen": "spannen", "spinne": "spinne",
           "biß": "biss", "fluß": "fluss"},
}
DE_EARLY = ("dunkeln", "rinde", "beutel", "laut", "ausstoßen", "lösch", "stählen", "stähle", "spannen", "spinne", "biß", "fluß")
# dictionary form the lemmatizer gives -> the right one (true of the language, not of one game)
LEMMA_FIX = {
    "en": {"thinke": "think", "springe": "spring", "develope": "develop", "growe": "grow", "swinge": "swing",
           "thanke": "thank"},
    "fr": {},
    "de": {"putz": "putzen", "millionen": "million", "lichen": "licht", "polle": "pollen", "trope": "tropen",
           "fossilie": "fossil", "außenden": "aussenden", "sing": "singen", "gleit": "gleiten", "schwarzer": "schwarz",
           "winde": "wind", "löffeln": "löffel", "arme": "arm",
           "riech": "riechen", "reib": "reiben", "beiß": "beißen", "liebst": "lieben", "weißer": "weiß",
           "verlorene": "verloren", "legendäre": "legendär", "mögliche": "möglich", "glaub": "glauben",
           "lach": "lachen", "trink": "trinken", "getroffene": "treffen", "getroffen": "treffen",
           "zugefügt": "zufügen", "zerschmettert": "zerschmettern", "photosynthese": "fotosynthese",
           "damien": "damit", "evtl": "eventuell", "mio": "million"},
}
# Left to the callers as extra_surface / extra_lemma: what holds in Pokémon text only (atk -> attack, minigears -> minigear).


def load_word_forms(path):
    """Read general_corpus/word_forms_<lang>.tsv.gz -> (vocab, cap_share)."""
    import gzip
    vocab, cap = {}, {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        next(f)
        for line in f:
            w, n, c = line.rstrip("\n").split("\t")[:3]
            vocab[w] = int(n)
            cap[w] = int(c) / int(n) if int(n) else 0
    return vocab, cap


def load_table(lang, path=None):
    """The shared table: word form -> dictionary form."""
    path = path or os.path.join(HERE, f"word_forms_{lang}.tsv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["form"]: r["counts_as"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


class Forms:
    def __init__(self, lang, cap_share=None, vocab=None, names=(), extra_surface=None, extra_lemma=None,
                 extra_early=(), general_fix=True, ing_rule=True, ing_vocab=None, ing_cap=None, table=True):
        """names, extra_surface: the caller's own forms, before the shared table. table=False: without the shared table.
        ing_vocab, ing_cap: form counts and capital shares of a large English text, for the rule on wrong forms in -e
        (growing -> growe); words of the shared table do not need it."""
        self.lang = lang
        self.cap = cap_share or {}
        self.vocab = vocab or {}
        self.names = names
        self.table = load_table(lang) if table is True else (table or {})
        self.extra = dict(extra_surface or {})
        self.surface_fix = dict(SURFACE_FIX.get(lang, {})) if general_fix else {}
        self.surface_fix.update(self.extra)
        self.lemma_fix = dict(LEMMA_FIX.get(lang, {})) if general_fix else {}
        self.lemma_fix.update(extra_lemma or {})
        self.ing_rule = ing_rule
        self.ing_vocab = ing_vocab or self.vocab
        self.ing_cap = ing_cap if ing_vocab else self.cap
        self.early = (set(DE_EARLY) if general_fix and lang == "de" else set()) | set(extra_early or ())
        self._cache = {}

    def _simple(self, w, capital):
        l = self.lang
        if w in self.names:
            return w
        if l in ("de", "en") and w.endswith("s") and w[:-1] in self.names:
            return w[:-1]
        if w in self.surface_fix:
            return self.surface_fix[w]
        src = w.capitalize() if (l == "de" and capital) else w
        r = simplemma.lemmatize(src, lang=l).lower()
        if l == "de" and r in ("jen", "dehn"):
            r = {"jen": "jener", "dehn": "dehnen"}[r]
        # English: the lemmatizer files some forms under a word in -e that is wrong (growing -> growe, winged -> winge). When a large
        # text hardly uses that word and does use the stem without -e, the form goes to the stem. Not for names.
        iv = self.ing_vocab
        if l == "en" and self.ing_rule and iv and r.endswith("e") and r != w:
            n = iv.get(w, 0); ic = self.ing_cap or {}
            if n and ic.get(w, 0) < 0.5 and iv.get(r, 0) < max(3, 0.002 * n):
                if w.endswith("ing") and len(w) > 5 and r == w[:-3] + "e":
                    st = w[:-3]
                    cands = [st] + ([st[:-1]] if len(st) > 2 and st[-1] == st[-2] else [])
                elif (w.endswith("ed") or w.endswith("es")) and r == w[:-1]:
                    cands = [w[:-2]]
                elif not w.startswith(r[:-1]):               # an irregular form (swore -> sweare)
                    cands = [r[:-1]]
                else:
                    cands = []
                cands = [c for c in cands if iv.get(c, 0) >= max(3, 0.2 * n) and ic.get(c, 0) < 0.5]
                if cands:
                    r = max(cands, key=lambda x: iv.get(x, 0))
        return r

    # German nouns
    def _german(self, w):
        gcap = self.cap
        gc = gcap.get(w, 0)
        if w in self.early:
            return self.surface_fix[w]
        L = self._simple(w, gc >= 0.5)
        if gc >= 0.8 and L != w and L in gcap and gcap[L] < 0.5:
            L = w
        if gc >= 0.5 and L != w and L not in gcap and L.endswith("en") and not w.endswith("n"):
            L = w
        return L

    def _one(self, w):
        if w not in self.names and w not in self.extra and w in self.table:
            return self.table[w]
        L = self._german(w) if self.lang == "de" else self._simple(w, False)
        return self.lemma_fix.get(L, L)

    def lemma(self, w):
        """Dictionary form of a lower-cased word; None when the word is not counted."""
        if w in self._cache:
            return self._cache[w]
        if "-" in w and w not in self.table:
            head, last = w.rsplit("-", 1)
            if len(last) == 1:
                r = w                                        # plan-b: the letter
            else:
                b = self._one(last)
                r = None if b is None else head + "-" + b
        else:
            r = self._one(w)
        self._cache[w] = r
        return r
