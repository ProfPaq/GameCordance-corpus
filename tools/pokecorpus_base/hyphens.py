"""French and German: one word spelled with and without a hyphen ((new, 12-27); the user, 12-26: "minor variations of the same word not being
grouped that arguably should be"). Two cases:
- one compound, two spellings: Link-Tausch and Linktausch, Team-Mitglied and Teammitglied, rendez-vous and rendezvous. Both count under the
  spelling the games use more.
- a word spelled out in syllables or letters: su-per, ga-ran-tieren, h-e-l-l-o. It counts under the word, if the games use the unbroken
  spelling more. (English cuts words at the hyphen;
  spellings.py joins them there.)
- French, the plural of a compound whose first part is inflected: grands-pères, sacs-poubelle, courts-circuits. They count under the
  singular (grand-père, sac-poubelle, court-circuit); lemmatizing the last part alone left them words of their own.
Verb + pronoun forms (est-elle) are left to spellings.py; KEEP holds the other forms whose letters happen to spell another word.
lemmatize.py applies it; general_rates.py and others.py (steps35) file their words by the same table (reps)."""
import collections
KEEP = {'fr': {'de-là', 't-on', 'la-s', 'la-n', 't-être', 't-êt', 'est-elle', 'a-t'}, 'de': set(), 'en': set()}
KEEP_PL = {'beaux', 'les', 'des', 'dés', 'quelques', 'galles', 'galle', 'thanks', 'états', 'sous', 'plus', 'très', 'plusieurs', 'dans', 'sans', 'pays', 'vis'}      # no plurals, or names (Nouvelle-Galles-du-Sud, États-Unis); les beaux-arts
class Hyphens:
    def __init__(self, lang, vocab, lem, split=lambda w: None):
        """vocab: uses of every word form; lem: its dictionary form; split: the parts of a verb + pronoun form, or None"""
        self.lang, self.vocab, self.lem, self.split, self.REP = lang, vocab, lem, split, {}
        if lang == 'en': return
        n = collections.Counter()
        for w, c in vocab.items(): n[self.lemma(w)] += c
        by = collections.defaultdict(list)
        for l in n:
            if l and l not in KEEP[lang] and not split(l): by[l.replace('-', '')].append(l)
        # Ver-waltungsservice: a word cut at the end of a line, no compound; the unbroken spelling wins if it is not much rarer
        cut = lambda l: '-' in l and not all(vocab.get(p, 0) > 1 or n[p] > 1 for p in l.split('-'))
        for k, ls in by.items():
            if len(ls) > 1:
                order = lambda l: (n[l], -l.count('-'), l); best = max(ls, key=order)
                if cut(best): best = max([l for l in ls if not cut(l) and 2 * n[l] >= n[best]] or [best], key=order)
                for l in ls:
                    if l != best: self.REP[l] = best
    def lemma(self, w):
        """the dictionary form; of a word spelled out in syllables, that of the word"""
        if self.lang != 'en' and '-' in w and w not in KEEP[self.lang]:
            j = w.replace('-', '')
            if len(j) > 2 and self.vocab.get(j, 0) > max(1, self.vocab.get(w, 0)) and not self.split(w): return self.lem(j) or j
        l = self.lem(w) or w
        if self.lang == 'fr' and '-' in l and not self.split(w):
            ps = l.split('-')
            for i, p in enumerate(ps[:-1]):
                if len(p) > 2 and p[-1] in 'sx' and p not in KEEP_PL:
                    q = self.lem(p)
                    if q and (q == p[:-1] or p.endswith('aux') and q == p[:-2] + 'l'): ps[i] = q
            l = '-'.join(ps)
        return l
    def __call__(self, l): return self.REP.get(l, l)
def reps(MAP, lang):
    """{letters: the spelling the base counts under}, from lemmatize.py's map, for word forms the base does not have"""
    return {} if lang == 'en' else {v.replace('-', ''): v for v in MAP.values() if v and '-' in v and v not in KEEP[lang]}
