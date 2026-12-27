"""Lexicons for the variant checks."""
import gzip, json, os, csv, collections, functools
import spacy_lookups_data, wordfreq
D = os.path.join(os.path.dirname(spacy_lookups_data.__file__), 'data')
def j(n): return json.load(gzip.open(os.path.join(D, n), 'rt', encoding='utf-8'))
def lemmas(L):
    if L in ('fr', 'en'):
        ix = j(f'{L}_lemma_index.json.gz'); return {w.lower(): p for p, ws in ix.items() for w in ws}
    return {w.lower(): '' for w in set(j('de_lemma_lookup.json.gz').values())}
def lookup(L): return {k.lower(): (v if isinstance(v, str) else v[0]).lower() for k, v in j(f'{L}_lemma_lookup.json.gz').items()}
def gc(L):
    G = {}
    for r in csv.DictReader(open(f'/home/claude/gc/general_corpus_{L}.tsv', encoding='utf-8'), delimiter='\t'):
        G[r['word']] = max(G.get(r['word'], 0), float(r['rate_per_million'] or 0))
    return G
def zipf(w, L): return wordfreq.zipf_frequency(w, L)
