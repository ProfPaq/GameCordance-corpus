"""The general corpus's rates under the base's dictionary forms (English, French, German); rewritten 12-28 for the twelfth build.

Since the twelfth build (branch general-corpus, commit 3fb7b5e) the general corpus files its words by the base's dictionary forms and decides spellings
with two dictionary forms with the base's own rules (twoforms.py, french_readings.py, german_readings.py of cfba02e), so every word form stays where it
has it. Left to do here:
- Word forms that the base has corrected since (SINCE) go to the base's word, exactly.
- A few spellings that the base decides by the English line of the message, which the general corpus does not have (nouvelles: news, or new; élevé;
  copieuse; geschickt), are divided in the same shares as in the games (_split.pkl). That is an estimate.
- Function words that are ordinary words in some lines (mine, will, son, Gene: ../content_readings.py) are divided in the shares found in the general
  corpus's example sentences (inputs/content_shares.tsv, content_shares.py): per source where a source has 30 or more, else over all four. Forms that are
  the ordinary word only (mining, êtres) go there whole. An estimate for the first, until the general corpus is counted with these rules.
- Words that miss a row there but have 40 uses or more get their rate, from form_counts_<lang>.tsv.gz (the uses of every word form under every dictionary
  form, per source).
- The rate is made as there: the highest and the lowest of the four sources dropped, the other two averaged.
- Everyday level: the row's own, when the row keeps most of its rate; else that of the row which gives the word most of its rate, or "cannot tell".
- Function words: the general corpus's list (tools/keyness/function_words.tsv, one mark per spelling, read by hand) by dictionary form.
Forms that the two file differently on purpose (general_corpus/forms_differing_from_games.tsv: att, chang, lv, adams) stay as they are there: in
general text they are other words. Rows of joined pairs (a space in the word) and rows of words with fewer uses are taken over.
Output <BUILD>/steps35/general_rates_<lang>.tsv, read by runs.py. Usage: general_rates.py en fr de"""
import os, sys, csv, gzip, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, twoforms as TF, content_readings as CR
SRC = ['encyclopedia', 'news', 'books', 'web']
TOOLS = os.path.join(C.GC, '..', 'tools', 'keyness')                 # the general corpus's own rules: branch general-corpus
def rd(p):
    o = gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8')
    with o as f: yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
# corrected in the base on 12-28, after the twelfth build: these word forms count under the word named here, wherever the general corpus has them
SINCE = {'en': {}, 'fr': {'sucré': 'sucré', 'sucrée': 'sucré', 'sucrés': 'sucré', 'sucrées': 'sucré', 'touchant': 'toucher', 'rusé': 'rusé', 'rusés': 'rusé', 'rusée': 'rusé', 'rusées': 'rusé'},
         'de': {'verdächtigen': 'verdächtig', 'verbündeten': 'verbündeter'}}
def theirs(L):
    """spellings that the general corpus divides by the sentence: the base's lists, which it has in tools/keyness/ since the twelfth build"""
    return TF.FORMS[L] | {'en': {'rose'}, 'fr': {'aura', 'auras', 'blanche', 'blanches', 'donna'}, 'de': {'weiß', 'weiss', 'krieg'}}[L]
if __name__ == '__main__':
    FW = collections.defaultdict(set)
    for r in rd(os.path.join(TOOLS, 'function_words.tsv')): FW[r['language']].add(r['word'])
    for L in sys.argv[1:] or ['en', 'fr', 'de']:
        BYL = pickle.load(open(C.p('forms', L, '_split.pkl'), 'rb')); T = theirs(L)
        SH = collections.defaultdict(lambda: [collections.Counter() for _ in SRC])
        for r in rd(os.path.join(C.HERE, 'inputs', 'content_shares.tsv')):
            if r['language'] == L: SH[r['form']][SRC.index(r['source'])][r['counts_as']] += int(r['uses'])
        rows = {r['word']: r for r in rd(os.path.join(C.GC, f'general_corpus_{L}.tsv'))}
        F = collections.defaultdict(dict)
        for r in rd(os.path.join(C.GC, f'form_counts_{L}.tsv.gz')): F[r['form']][r['counts_as']] = ([int(r[s]) for s in SRC], int(r['uses_with_capital']) / max(1, int(r['uses'])))
        top = max((r for r in rows.values() if ' ' not in r['word']), key=lambda r: float(r['rate_per_million']))['word']
        per = [sum(v[top][0][k] for w, v in F.items() if top in v) / float(rows[top][s]) for k, s in enumerate(SRC)]        # million words per source
        N = collections.defaultdict(lambda: [0.0] * 4); GIVE = collections.defaultdict(collections.Counter); own = 0.0; tot = 0; OWNW = collections.Counter()
        UNDER = collections.Counter(); U4 = collections.defaultdict(lambda: [0] * 4)      # uses under each of the general corpus's dictionary forms
        for w, v in F.items():
            for o, (n, cap) in v.items():
                UNDER[o] += sum(n)
                for k in range(4): U4[o][k] += n[k]
        # the table's rate leaves out the uses in joined pairs (united states has a row of its own): the same share comes off here
        LESS = {o: [float(rows[o][s] or 0) * per[k] / u[k] if u[k] else 1 for k, s in enumerate(SRC)] for o, u in U4.items() if o in rows}
        def add(x, n, o):
            f = LESS.get(o, (1, 1, 1, 1))
            for k in range(4): N[x][k] += n[k] * f[k]
            GIVE[x][o] += sum(n)
        for w, v in F.items():
            sp = BYL.get(w); known = {y for y in list(sp['low']) + list(sp['cap']) if y} if sp else set()
            for o, (n, cap) in v.items():
                m0 = sum(n); tot += m0
                if w in CR.ALWAYS[L]: add(CR.ALWAYS[L][w], n, o); continue
                if w in CR.FORMS[L] and w not in ('faits', 'sauve', 'sauves') and o in FW[L] and w in SH:
                    cs = [collections.Counter({y: m for y, m in c.items() if not y or y == 'fait' or '/' in y}) for c in SH[w]]; al = sum(cs, collections.Counter())
                    for y in al:
                        add(y or o, [a * (c if sum(c.values()) >= 30 else al)[y] / sum((c if sum(c.values()) >= 30 else al).values()) for a, c in zip(n, cs)], o)
                    continue
                if len(known) > 1 and len(v) == 1 and w not in T:              # divided by the base only: as the base divides it
                    lo, up = sp['low'], sp['cap']; both = collections.Counter(lo) + collections.Counter(up)
                    for c, share in ((lo, 1 - cap), (up, cap)):
                        c = c if sum(c.values()) >= 5 else both; z = sum(c.values())
                        for y, m in c.items():
                            if y and m and share: add(y, [a * share * m / z for a in n], o)
                    own += m0; OWNW[w] += m0; continue
                add(SINCE[L].get(w, o), n, o)
        out = []
        for w, n in N.items():
            if sum(GIVE[w].values()) < 40: continue
            r = sorted(a / b for a, b in zip(n, per)); rate = (r[1] + r[2]) / 2
            o = max(GIVE[w], key=lambda k: (GIVE[w][k], k))
            if '/' in w: lv = 'cannot tell'
            elif w in rows and GIVE[w].get(w, 0) >= sum(GIVE[w].values()) / 2: lv = rows[w]['everyday_level']
            elif o in rows and GIVE[w][o] >= UNDER[o] / 2: lv = rows[o]['everyday_level']           # the whole row under a new name: goodie, goody
            else: lv = 'cannot tell'
            out.append((w, rate, lv, w in FW[L]))
        have = {x[0] for x in out}
        for w, r in rows.items():
            if w not in have: out.append((w, float(r['rate_per_million'] or 0), r['everyday_level'], r['function_word'] == 'yes'))
        out.sort(key=lambda x: (-x[1], x[0])); 
        with open(C.p('steps35', f'general_rates_{L}.tsv'), 'w', encoding='utf-8', newline='') as fh:
            wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow(['word', 'rate_per_million', 'everyday_level', 'function_word'])
            for w, r, lv, fn in out: wr.writerow([w, round(r, 4), lv, 'yes' if fn else 'no'])
        # a check: words nobody moved must come out with the general corpus's own rate
        R = {w: r for w, r, lv, fn in out}; same = [w for w in N if w in rows and w in R and set(GIVE[w]) == {w} and abs(GIVE[w][w] - UNDER[w]) < 1]
        d = max((abs(R[w] - float(rows[w]['rate_per_million'])) / max(.01, float(rows[w]['rate_per_million'])), w) for w in same)
        print(L, 'rows', len(rows), '->', len(out), f'| divided as in the games {100 * own / tot:.2f} % ({len(OWNW)} spellings: {" ".join(sorted(OWNW, key=OWNW.get, reverse=True))}) | largest difference from the table for a word nobody moved: {100 * d[0]:.2f} % ({d[1]})', flush=True)
