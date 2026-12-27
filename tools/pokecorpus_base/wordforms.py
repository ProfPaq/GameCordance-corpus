"""inputs/word_forms_<lang>.tsv: the dictionary form of every word form of PokéCorpus that forms.py files wrongly or leaves inflected
((new, 12-26); how the tables were made: word_forms/README.md). form -> counts_as, for word forms without a hyphen; a French or German
hyphenated word goes by its last part (rulebook 5.9a, 12-20)."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
def table(lang):
    p = os.path.join(HERE, 'inputs', f'word_forms_{lang}.tsv')
    if not os.path.exists(p): return {}
    return {r['form']: r['counts_as'] for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')}
class Lemma:
    """lemma(raw): the table's form, else forms.py's (F.lemma). settled(raw): is the table's word final?"""
    def __init__(self, lang, F):
        self.F, self.T, self.lang, self.cache = F, table(lang), lang, {}
    def settled(self, raw):
        return (raw.rsplit('-', 1)[-1] if self.lang != 'en' else raw) in self.T
    def __call__(self, raw):
        if raw in self.cache: return self.cache[raw]
        if raw in self.T: L = self.T[raw]
        elif self.lang != 'en' and '-' in raw and len(raw.rsplit('-', 1)[1]) == 1: L = raw          # disque-a, plan-b: the letter
        elif self.lang != 'en' and '-' in raw and raw.rsplit('-', 1)[1] in self.T:
            a, b = raw.rsplit('-', 1); L = a + '-' + self.T[b]
        else: L = self.F.lemma(raw)
        self.cache[raw] = L
        return L
