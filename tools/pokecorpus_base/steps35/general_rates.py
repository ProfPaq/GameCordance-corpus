"""The general corpus's rates under the base's dictionary forms (English, French, German); (new, 12-26).

The general corpus (tenth build) files its words by forms.py alone, the base by forms.py corrected with inputs/word_forms_<lang>.tsv:
machen stood under "mach" on one side and under "machen" on the other. Its tables cannot be corrected row by row, because a row adds
up word forms that now go to different words. word_forms_<lang>.tsv.gz has the uses of every word form (5 uses or more), so each row is
taken apart and filed again:
- a word form's old row is what forms.py gives it with the general corpus's own counts (tools/general_corpus/build_efd.py);
- its share of the row's rate is its share of the row's uses (the rate is the mean of the two middle sources of four; the uses per
  source are not kept per word form);
- its new dictionary form is the base's (build/forms/<lang>/_map.pkl, written by lemmatize.py), for a word form the base does not have the
  base's form of the old dictionary form; French elided words (l', j', qu') and aujourd'hui as apostrophes.py has them, verb + pronoun
  forms (laisse-moi) under the verb and the pronoun, as spellings.py has them;
- a word form without a row (a gap of the tenth build: mit, selbst, fort and four more German words) counts as uses per million words;
- everyday level and function-word mark come from the old row that gives the new word most of its rate; without a row the mark comes
  from the list the general corpus itself uses (tools/keyness/funcwords.py), as it does for a word of that list whose old row is
  another word's (mit stood under Mitte, middle). A word that gets most of its rate from a divided word form
  (below) keeps the marks of its own old row; without one its level is "cannot tell" (Bleibe must not be everyday because bleiben is).
- (12-27) a word form that the base files under one word or another by the line (left, parti, weiß; lemmatize.py, twoforms.py) is divided as
  the base divides it, uses with and without a capital apart (_split.pkl): the general corpus has no lines to read, but it counts capitals.
A dictionary form with fewer than 40 uses has no row, as in the general corpus.
Output <BUILD>/steps35/general_rates_<lang>.tsv, read by runs.py. Usage: general_rates.py en fr de"""
import os, sys, csv, gzip, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, forms as FM, apostrophes as AP, spellings as SP, funcwords, hyphens
FUNC = {'en': funcwords.EN, 'fr': funcwords.FR, 'de': funcwords.DE}
# (12-27) words with a meaning that the general corpus marks as function words, because a preposition, a pronoun or an ending is spelled like them:
# German Kraft (power; kraft, by virtue of), Dank (thanks; dank, owing to), laut (loud; laut, according to), sicher (sure); French creux, somme, séjour
CONTENT = {'en': set('outing ironwork quack kid'.split()), 'fr': set('creux somme séjour complément kid sir land angela kate walter'.split()),
           'de': set('kraft dank danken laut sicher nah'.split())}
# and function words that the general corpus files under another word: jeglicher (any), thyself
FUNC['de'] = FUNC['de'] | {'jeglich'}; FUNC['en'] = FUNC['en'] | {'thyself'}
for L in sys.argv[1:] or ['en', 'fr', 'de']:
    uses, caps = {}, {}
    with gzip.open(os.path.join(C.GC, f'word_forms_{L}.tsv.gz'), 'rt', encoding='utf-8') as f:
        next(f)
        for line in f:
            w, n, c = line.rstrip('\n').split('\t'); uses[w] = int(n); caps[w] = int(c)
    F = FM.Forms(L, cap_share={w: caps[w] / n for w, n in uses.items()}, vocab=uses)
    MAP = pickle.load(open(C.p('forms', L, '_map.pkl'), 'rb'))
    rows = {}
    for r in csv.DictReader(open(os.path.join(C.GC, f'general_corpus_{L}.tsv'), encoding='utf-8'), delimiter='\t'):
        rate = float(r['rate_per_million'] or 0)
        if r['word'] not in rows or rate > rows[r['word']][0]: rows[r['word']] = (rate, r['everyday_level'], r['function_word'] == 'yes')
    HY = hyphens.reps(MAP, L); BYL = pickle.load(open(C.p('forms', L, '_split.pkl'), 'rb'))
    def last(w):                       # a word form the base does not have
        if L != 'en' and '-' in w:
            a, b = w.rsplit('-', 1); o = a + '-' + (MAP.get(b) or F.lemma(b) or b)
        else: o = F.lemma(w) or w; o = MAP.get(o, o)
        return HY.get(o.replace('-', ''), o)      # Linktausch under Link-Tausch, as the base has it (hyphens.py)
    old, new, osum, split = {}, {}, collections.Counter(), {}
    for w, n in uses.items():
        o = F.lemma(w) or w; old[w] = o; osum[o] += n
        if L == 'fr' and w in AP.FR_ELIDED: x = MAP.get(AP.FR_ELIDED[w], AP.FR_ELIDED[w])
        elif L == 'fr' and w == 'aujourd': x = "aujourd'hui"
        elif L == 'fr' and w == 'hui': x = None
        elif L == 'de' and w == 's': x = 'es'
        else: x = MAP[w] if w in MAP else last(w)
        if L == 'fr' and '-' in w:                     # laisse-moi: laisser and moi (rulebook 5.9a, 12-26)
            vp = SP.verb_pronoun(w, lambda y: MAP.get(y, y), None)
            if vp: split[w] = vp; x = vp[0]
        new[w] = x
    tot = sum(uses.values())
    rate, nu, part = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter); norow = collections.Counter(); divided = collections.Counter()
    for w, n in uses.items():
        o, x = old[w], new[w]
        if not x: continue
        parts = [(x, n)]
        if w in split: parts = [(y, n) for y in split[w]]
        if w in BYL:
            lo, up = BYL[w]['low'], BYL[w]['cap']; both = collections.Counter(lo) + collections.Counter(up); d = collections.Counter()
            for k, m in ((lo, n - caps[w]), (up, caps[w])):
                k = k if sum(k.values()) >= 5 else both; s = sum(k.values())
                for y, c in k.items(): d[y] += m * c / s
            parts = [(y, m) for y, m in d.items() if m]
        for x, m in parts:
            r = rows[o][0] * m / osum[o] if o in rows else m * 1e6 / tot
            if o not in rows: norow[o] += m
            rate[x] += r; nu[x] += m; part[x][o] += r
            if w in BYL: divided[x] += r
    out = []
    for w, r in rate.items():
        if nu[w] < 40: continue
        o = max(part[w], key=lambda k: (part[w][k], k))
        if divided[w] > r / 2 and o != w: o = w
        lv, fn = (rows[o][1], rows[o][2]) if o in rows else ('cannot tell', False)
        if o != w: fn = False                                                       # another word's mark: wollen's for Wolle (wool)
        fn = (fn or w in FUNC[L]) and w not in CONTENT[L]                           # mit stood under Mitte
        out.append((w, r, lv, fn))
    have = {w for w, *_ in out}
    for w, (r, lv, fn) in rows.items():       # pairs of words, and rows whose word forms are all under 5 uses
        if w not in osum and w not in have: out.append((w, r, lv, fn))
    out.sort(key=lambda x: (-x[1], x[0]))
    p = C.p('steps35', f'general_rates_{L}.tsv')
    with open(p, 'w', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow(['word', 'rate_per_million', 'everyday_level', 'function_word'])
        for w, r, lv, fn in out: wr.writerow([w, round(r, 4), lv, 'yes' if fn else 'no'])
    moved = sum(n for w, n in uses.items() if new[w] != old[w]); big = sorted(((n, w) for w, n in norow.items() if n >= 1000), reverse=True)[:15]
    print(L, 'word forms', len(uses), '| rows before', len(rows), 'after', len(out), f'| uses filed under another word {100 * moved / tot:.2f} %', '| without a row before:', ' '.join(f'{w}:{n}' for n, w in big), flush=True)
