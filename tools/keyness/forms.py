"""Dictionary forms for English, French and German: one piece of code for game text and for the general corpus.

Made 2026-12-24 from the type keyness builders (branch type-keyness-builders: lemmatize_freq.py, defix.py and the
FIX5 table of rebuild5.py), so that a word is filed under the same form on both sides. Japanese does not go through
this module: both sides count it with tokens_ja() in freq.py (--compounds katakana).

How a word is counted
- Words are lower-cased. English: runs of letters (a hyphen or apostrophe ends a word). French and German: a
  hyphenated word is one word, and its dictionary form is taken from its last part (sous-fifres -> sous-fifre).
- Dictionary forms come from simplemma, corrected by rules that need two tables made from the text being counted
  (or from a larger text in the same language):
    vocab      {lower-cased word form: uses}
    cap_share  {lower-cased word form: share of its uses written with a capital}
- German: a word mostly written with a capital is lemmatized as a noun. A noun keeps its own form when the
  lemmatizer would turn it into a word that is mostly written lowercase (Futter -> futtern), or into a form in -en
  that the text never uses (Art -> aren).
- French and German: an inflected form the lemmatizer leaves alone loses its ending when the stem is itself a word
  of the text (German -en -em -er -es, and -t/-et -> -en; French -es -s).
- English (added 2026-12-24, not in the type keyness builders): the lemmatizer files some forms under a word in -e
  that is wrong (growing -> growe, thinking -> thinke, developed -> develope, winged -> winge). When English hardly
  uses that word in -e (under 3 times, or under 1 in 500 of the form's own uses) and does use the stem without -e
  (at least a fifth as often as the form), the form goes to the stem (grow, think, develop, wing). Names are left
  alone: the form and the stem must both be mostly written lowercase. Otherwise the
  lemmatizer's form stays (losing -> lose, united -> unite, opposing -> oppose).
  "English" here should be a large text: a small one has too few uses of oppose or pore to judge by (found in the
  type keyness text, 2026-12-24). Pass ing_vocab and ing_cap = the form counts and capital shares of the general
  corpus (general_corpus/word_forms_en.tsv.gz; load_word_forms() reads both). Without ing_vocab the rule falls back on
  vocab. A form the large text does not have is left as the lemmatizer gives it. Switch off with ing_rule=False.
- SURFACE_FIX and LEMMA_FIX hold the corrections that are true of the language whatever the text. Corrections that
  only hold in one game's text (abbreviations such as atk, a game's own names, French porte -> porter in move
  descriptions) are passed in by the caller as extra_surface and extra_lemma. A value of None drops the word.

Use
    f = Forms('de', cap_share=..., vocab=...)
    for surface, capital in words(text, 'de'):
        form = f.lemma(surface)          # None: not counted
"""
import re
import simplemma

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
# Left to the type keyness builders as extra_surface / extra_lemma (they hold in Pokémon text, not in general):
#   lemmatize_freq.FIX: en leaves -> leaf, minigears -> minigear
#   defix.POST: funk -> funke, hochgiftige, psychokinetische, vulkanischen, elektromagnetischen, schneereichen,
#               giftsporen, psykräfte, wassersalven, wassergeschosse; klauen -> klaue when mostly capitalised
#   rebuild5.FIX5: every entry not listed in LEMMA_FIX above (abbreviations, region genitives, the French verb forms)


def load_word_forms(path):
    """Read general_corpus/word_forms_<lang>.tsv.gz -> (vocab, cap_share)."""
    import gzip
    vocab, cap = {}, {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        next(f)
        for line in f:
            w, n, c = line.rstrip("\n").split("\t")
            vocab[w] = int(n)
            cap[w] = int(c) / int(n)
    return vocab, cap


class Forms:
    def __init__(self, lang, cap_share=None, vocab=None, names=(), extra_surface=None, extra_lemma=None,
                 extra_early=(), general_fix=True, ing_rule=True, ing_vocab=None, ing_cap=None):
        self.lang = lang
        self.cap = cap_share or {}
        self.vocab = vocab or {}
        self.names = names
        self.surface_fix = dict(SURFACE_FIX.get(lang, {})) if general_fix else {}
        self.surface_fix.update(extra_surface or {})
        self.lemma_fix = dict(LEMMA_FIX.get(lang, {})) if general_fix else {}
        self.lemma_fix.update(extra_lemma or {})
        self.ing_rule = ing_rule
        self.ing_vocab = ing_vocab or self.vocab
        self.ing_cap = ing_cap if ing_vocab else self.cap
        # defix.SURF: German forms settled before the noun rule; other fixed forms go through it
        self.early = (set(DE_EARLY) if general_fix and lang == "de" else set()) | set(extra_early or ())
        self._cache = {}

    # lemmatize_freq.lem(): names, fixed forms, simplemma, endings
    def _simple(self, w, capital):
        l, vocab = self.lang, self.vocab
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
        if l in ("de", "fr") and r == w and vocab:
            for suf in (("en", "em", "er", "es") if l == "de" else ("es", "s")):
                st = w[:-len(suf)]
                if w.endswith(suf) and len(st) >= 4 and vocab.get(st, 0) >= max(3, 0.1 * vocab.get(w, 0)):
                    r = st
                    break
            if l == "de" and r == w:
                for suf, rep in (("et", "en"), ("t", "en")):
                    if w.endswith(suf) and (w[:-len(suf)] + rep) in vocab:
                        r = w[:-len(suf)] + rep
                        break
        iv = self.ing_vocab
        if l == "en" and self.ing_rule and iv and r.endswith("e") and r != w:
            n = iv.get(w, 0); ic = self.ing_cap or {}
            # not for names (Hades, Merced): the form must be mostly written lowercase
            if n and ic.get(w, 0) < 0.5 and iv.get(r, 0) < max(3, 0.002 * n):       # English hardly uses the word in -e
                if w.endswith("ing") and len(w) > 5 and r == w[:-3] + "e":
                    st = w[:-3]
                    cands = [st] + ([st[:-1]] if len(st) > 2 and st[-1] == st[-2] else [])
                elif (w.endswith("ed") or w.endswith("es")) and r == w[:-1]:
                    cands = [w[:-2]]
                elif not w.startswith(r[:-1]):               # an irregular form (swore -> sweare)
                    cands = [r[:-1]]
                else:
                    cands = []
                cands = [c for c in cands if iv.get(c, 0) >= max(3, 0.2 * n) and ic.get(c, 0) < 0.5]   # and uses the stem, as an ordinary word
                if cands:
                    r = max(cands, key=lambda x: iv.get(x, 0))
        return r

    # defix.de_lem(): German nouns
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
        L = self._german(w) if self.lang == "de" else self._simple(w, False)
        return self.lemma_fix.get(L, L)

    def lemma(self, w):
        """Dictionary form of a lower-cased word; None when the word is not counted."""
        if w in self._cache:
            return self._cache[w]
        if "-" in w:
            head, last = w.rsplit("-", 1)
            b = self._one(last)
            r = None if b is None else head + "-" + b
        else:
            r = self._one(w)
        if r is not None:
            r = self.lemma_fix.get(r, r)
        self._cache[w] = r
        return r
