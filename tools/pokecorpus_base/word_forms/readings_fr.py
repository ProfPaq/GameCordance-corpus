"""inputs/readings_fr.tsv and inputs/word_classes_fr.tsv.gz: French spellings that are a verb form and a noun or an adjective as well (new, 12-27).

    readings_fr.py        BASE_BUILD and GC_DIR as in config.py; LEFFF=<lefff-3.4.mlex> (word_forms/README.md says where it is from)

A spelling is on the list when Lefff knows it as a finite verb form of one word and as a noun or adjective of another. french_readings.py is
applied to it when both readings really occur: at least three times each and in 1.5 % of the uses, after words that leave no doubt (un, ce, son,
de ... for the noun; je, il, qui, ne, se ... for the verb; est, très ... for the adjective), in the counted game lines; or in the general corpus,
by its neighbour table, in 3 % and at least 20 uses. DROP: readings that no line shows (sors as a noun, piler, rober), participles without a noun.
usual: the reading most frequent after such words; verb_share: the verb's share there."""
import os, sys, re, csv, gzip, pickle, collections, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import config as C
IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'inputs')
DROP = set('''est été plus as fait dit doit sommes étais fût sois tiens devons contre point content aura auras étant compris faites atteint finis garantis fournis
 éteint maudit commis aperçus suivis joint disparus promis interdit réduit inscrit repris reçus connus enduit distrait bouge pile prie monte sors tire saute coule rate lève enlève rit ris lise orne range
 procure attache chauffe combine anime verse cannes pus poussa partis robe vit pars laisse cherche outre marina subit parent tapis dalle crâne console consoles vogue barbes leva serra lut stipule opéra opéras longe corse délivre redoute épouvante'''.split())
NOUN = {'cours': 'cours', 'sens': 'sens', 'lit': 'lit', 'avions': 'avion', 'savons': 'savon', 'fonds': 'fond', 'voies': 'voie', 'marie': 'marie', 'montres': 'montre', 'restes': 'reste', 'bois': 'bois', 'souris': 'souris', 'passions': 'passion', 'lis': 'lis', 'seconde': 'seconde', 'marine': 'marine', 'écrit': 'écrit', 'produit': 'produit', 'permis': 'permis', 'compromis': 'compromis', 'mise': 'mise', 'mises': 'mise', 'prise': 'prise', 'prises': 'prise', 'élus': 'élu', 'acquis': 'acquis', 'mets': 'mets', 'vis': 'vis', 'extrait': 'extrait', 'teint': 'teint'}
VERB = {'prise': 'prendre', 'prises': 'prendre', 'mise': 'mettre', 'mises': 'mettre', 'vis': 'vivre', 'lis': 'lire', 'faille': 'falloir', 'souris': 'sourire', 'voie': 'voir', 'voies': 'voir', 'court': 'courir', 'cours': 'courir', 'marine': '', 'seconde': '', 'fonds': 'fondre', 'fond': 'fondre', 'tienne': 'tenir', 'sorte': 'sortir', 'sortes': 'sortir', 'somme': 'sommer', 'vive': 'vivre', 'batte': 'battre', 'produit': 'produire', 'permis': 'permettre', 'écrit': 'écrire', 'compromis': 'compromettre', 'élus': 'élire', 'acquis': 'acquérir'}
ADJ = {'tienne': 'tien', 'vive': 'vif', 'marine': 'marin', 'seconde': 'second'}
NO_NOUN = set('vive dure fausse fausses présente présentes complète active précise contente continue valide sèche creuse inquiète prête prêtes célèbre sombre tienne vives sèches célèbres sombres précises lasse grise grises'.split())
def lefff():
    p = os.environ['LEFFF']
    E = collections.defaultdict(set)
    with open(p, encoding='utf-8') as f:
        for l in f:
            x = l.rstrip('\n').split('\t')
            if len(x) >= 4: E[unicodedata.normalize('NFC', x[0]).lower()].add((x[1], x[2].lower(), x[3]))
    return E
LE = lefff()
def tags(w, c): return {x[2] for x in LE.get(w, ()) if x[0] == c and not (c != 'v' and x[2].startswith('K'))}
def finite(w): return {t for t in tags(w, 'v') if not re.match(r'[KGW]', t)}
GD = C.GC
gc = collections.defaultdict(dict)
with gzip.open(os.path.join(GD, 'form_counts_fr.tsv.gz'), 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE): gc[r['form']][r['counts_as']] = int(r['uses'])
left = collections.defaultdict(collections.Counter)
with gzip.open(os.path.join(GD, 'neighbours_fr.tsv.gz'), 'rt', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE): left[r['right']][r['left']] += int(r['total'])
# ---- the counted game lines: tokens and marks
import freq as Fq
from toklib import prenorm, preclean
def counted(L):
    """the counted, newly written lines (steps35/corpus_<lang>.pkl.gz of a finished base): [(text, tokens)]"""
    kept = {r[0] for r in pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))['recs'] if r[7]}; out = []
    for g in C.ORDER:
        if not os.path.exists(C.p('tok', f'{g}.pkl.gz')): continue
        M = {m[0]: (m[1], m[4].get(L, '')) for m in C.messages(g)}
        for u, rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).items():
            if u in kept and rec.get(L): out.append((unicodedata.normalize('NFKC', prenorm(Fq.clean(preclean(C.restored(M[u][0], L, M[u][1]))), L)), [tuple(x) for x in rec[L]]))
    return out
TX = counted('fr')
vocab = collections.Counter(t[1] for s, ts in TX for t in ts if not t[2])
# ---- 1. classes of all words of the games and of the general corpus
keep = [w for w in sorted(set(gc) | set(vocab)) if w in LE]
def j(x): return ','.join(t or '-' for t in sorted(x))
with gzip.GzipFile(os.path.join(IN, 'word_classes_fr.tsv.gz'), 'wb', mtime=0) as f:
    f.write('word\tnoun\tadjective\tverb\tparticiple\tinfinitive\n'.encode())
    for w in keep:
        v = tags(w, 'v'); row = (w, j(tags(w, 'nc')), j(tags(w, 'adj')), j(finite(w)), 'x' if any(t[:1] == 'K' for t in v) else '', 'x' if any(t[:1] == 'W' for t in v) else '')
        if any(row[1:]): f.write(('\t'.join(row) + '\n').encode())
# ---- 2. the spellings, a first list without usual readings, so that french_readings can be loaded
P = os.path.join(IN, 'readings_fr.tsv')
H = ['form', 'noun', 'adjective', 'verb', 'usual', 'verb_share', 'applied', 'uses_in_games', 'uses_in_general_corpus']
def write(rows):
    with open(P, 'w', encoding='utf-8') as f:
        f.write('\t'.join(H) + '\n')
        for r in rows: f.write('\t'.join(map(str, r)) + '\n')
write([])
import french_readings as FR
V1 = pickle.load(open(C.p('forms', 'fr', '_map.pkl'), 'rb'))
def lemma(w, c, given):
    if w in given: return given[w]
    s = sorted({x[1] for x in LE[w] if x[0] == c and (c != 'v' or not re.match(r'[KGW]', x[2])) and not (c != 'v' and x[2].startswith('K'))})
    if not s: return ''
    b = V1.get(w)
    return b if b in s else min(s, key=lambda x: (-sum(gc.get(x, {}).values()), x))
W = [w for w in sorted(set(gc) | set(vocab)) if w in LE and w not in DROP and finite(w) and (tags(w, 'nc') or tags(w, 'adj'))]
W = [w for w in W if {x[1] for x in LE[w] if x[0] in ('nc', 'adj')} - {x[1] for x in LE[w] if x[0] == 'v'}]
WS = set(W); at = collections.defaultdict(list)
for s, ts in TX:
    if any(t[1] in WS and not t[2] for t in ts):
        m = FR.marks(s, ts)
        for i, t in enumerate(ts):
            if t[1] in WS and not t[2]: at[t[1]].append((ts, i, m))
STRICT = FR.DET | FR.SUBJ | FR.PREP | FR.CLIT
for w in W:
    more = FR.ETRE | FR.DEGREE if FR.info(w)['a'] else frozenset()
    c = collections.Counter(FR.reading(w, ts, i, m) for ts, i, m in at[w] if i and not m[i] and ts[i - 1][1] in STRICT | more); c.pop(None, None)
    if c['a'] and c['n'] and not (w in ('seconde', 'marine')): c['n'] += c['a'] if c['n'] >= c['a'] else 0; c['a'] += c['n'] if c['a'] > c['n'] else 0
    if c: FR.DFLT[w] = c.most_common(1)[0][0]; FR.SHARE[w] = c['v'] / (c['v'] + max(c['n'], c['a']))
FR.DFLT['marie'] = 'n'; FR.DFLT['louche'] = 'a'
SV = set('je j tu il on ils qui ne n me m te se s'.split()); SN = (FR.DET | FR.PREP) - {'tout', 'toute', 'tous', 'toutes'}
ND = 'un ce mon ton son notre votre leur quel chaque aucun quelque plusieurs'.split(); VD = 'je tu il on qui ne se me te ils'.split()
# participles that are nouns as well (partie, vue, écrit): the forms word_forms/two_forms.py found after avoir and être
PART = {}
with open(os.path.join(IN, 'participles_fr.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'): PART[r['form']] = (r['noun'], r['verb'])
rows = []; n_used = 0
extra = set(PART) - set(W); ep = collections.defaultdict(list)
for s, ts in TX:
    if any(t[1] in extra and not t[2] for t in ts):
        m = FR.marks(s, ts)
        for i, t in enumerate(ts):
            if t[1] in extra and not t[2]: ep[t[1]].append((ts, i, m))
for w in sorted(extra):
    FR.DFLT.pop(w, None)
    c = collections.Counter(FR.participle(w, ts, i, m, FR.info(w), None, 0) for ts, i, m in ep[w]); c.pop(None, None)
    u = 'v' if c['v'] > c['n'] else 'n'; FR.DFLT[w] = u; n_used += 1
    rows.append((w, PART[w][0], '', PART[w][1], u, f"{c['v'] / max(1, sum(c.values())):.2f}", 'yes', len(ep[w]), sum(gc.get(w, {}).values())))
for w in W:
    e = FR.info(w); g = collections.Counter()
    for ts, i, m in at[w]:
        p = ts[i - 1][1] if i and not m[i] else ''
        if p in SV: g['v'] += 1
        elif p in SN and FR.fits(e['n'], p): g['n'] += 1
        elif p in FR.ETRE | FR.DEGREE and e['a']: g['n'] += 1
    n = sum(gc.get(w, {}).values()); f = max(gc[w], key=gc[w].get) if gc.get(w) else None
    N = {x[1] for x in LE[w] if x[0] in ('nc', 'adj')}; V = {x[1] for x in LE[w] if x[0] == 'v'}
    gn, gv = sum(left[f][x] for x in ND), sum(left[f][x] for x in VD)
    game = min(g['v'], g['n']) >= 3 and min(g['v'], g['n']) >= .015 * (g['v'] + g['n'])
    gen = n >= 300 and (f in N and f not in V and gv >= max(20, .03 * (gn + gv)) or f in V and f not in N and gn >= max(20, .03 * (gn + gv)))
    used = game or gen or w in PART or w in ('permis', 'compromis', 'élus', 'acquis') or w in ('seconde', 'marine', 'continue', 'tienne', 'diffuse', 'apparente', 'fréquente')
    if not used and w not in FR.DFLT: continue
    n_used += used
    if w in PART: rows.append((w, PART[w][0], '', PART[w][1], FR.DFLT.get(w, 'n'), f"{FR.SHARE.get(w, 0):.2f}", 'yes', len(at[w]), n)); continue
    rows.append((w, '' if w in NO_NOUN else lemma(w, 'nc', NOUN), lemma(w, 'adj', ADJ), lemma(w, 'v', VERB), FR.DFLT.get(w, 'n' if e['n'] else 'a'), f"{FR.SHARE.get(w, 0):.2f}", 'yes' if used else '', len(at[w]), n))
write(rows)
print(len(keep), 'words with classes;', len(rows), 'spellings,', n_used, 'with both readings alive,', sum(r[7] for r in rows if r[6]), 'uses in the games')
