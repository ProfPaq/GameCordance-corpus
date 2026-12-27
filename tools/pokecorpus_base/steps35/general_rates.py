"""The general corpus's rates under the base's dictionary forms (English, French, German); rewritten 12-27 for the eleventh build.

Since the eleventh build the general corpus files its words by the base's dictionary forms and decides spellings with two dictionary forms in the
sentence, so its tables can be read as they are for 99.8 % of the uses. What the base has corrected since (won't, the French spellings that are a noun and a
verb, German nouns with a capital) is filed again here, from form_counts_<lang>.tsv.gz: the uses of every word form under every dictionary form,
per source.
- A word form that the general corpus has under one dictionary form goes to the base's (build/forms/<lang>/_map.pkl), per source and exactly.
- A word form that both divide by the sentence stays as the general corpus divided it.
- A word form that only the base divides so far (OWN: the lists of twoforms.py, french_readings.py and german_readings.py that are not yet in the general corpus's
  tools/keyness/) is divided as the base divides it (_split.pkl): in German by the general corpus's own counts of capitals, in French and
  English in the same shares as in the games. That is an estimate; it ends when the general corpus is counted with the same lists.
- The rate is made as there: the highest and the lowest of the four sources dropped, the other two averaged.
- Everyday level: the row's own, when the row keeps most of its rate; else that of the row which gives the word most of its rate, or "cannot tell".
- Function words: the general corpus's list (tools/keyness/function_words.tsv, one mark per spelling, read by hand) by dictionary form.
A dictionary form with fewer than 40 uses has no row, as in the general corpus. Rows of joined pairs (a space in the word) are taken over.
Output <BUILD>/steps35/general_rates_<lang>.tsv, read by runs.py. Usage: general_rates.py en fr de"""
import os, sys, csv, gzip, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C, twoforms as TF, french_readings as FR
SRC = ['encyclopedia', 'news', 'books', 'web']
TOOLS = os.path.join(C.GC, '..', 'tools', 'keyness')                 # the general corpus's own rules: branch general-corpus
def rd(p):
    o = gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8')
    with o as f: yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
def theirs(L):
    """spellings that the general corpus divides by the sentence"""
    out = {r['form'] for r in rd(os.path.join(TOOLS, 'two_forms.tsv')) if r['language'] == L}
    if L == 'fr' and os.path.exists(os.path.join(TOOLS, 'readings_fr.tsv')): out |= {r['form'] for r in rd(os.path.join(TOOLS, 'readings_fr.tsv')) if r['applied'] == 'yes'} | {'est', 'été'}
    if L == 'de': out |= set('heiße heißen lauten reiche schick irre weise gefallen'.split())          # the rules it had before german_readings.py
    if L == 'en': out |= set(TF.EN) | (set(TF.EN2) if '_en2' in open(os.path.join(TOOLS, 'twoforms.py'), encoding='utf-8').read() else set())
    return out
if __name__ == '__main__':
    FW = collections.defaultdict(set)
    for r in rd(os.path.join(TOOLS, 'function_words.tsv')): FW[r['language']].add(r['word'])
    for L in sys.argv[1:] or ['en', 'fr', 'de']:
        MAP = pickle.load(open(C.p('forms', L, '_map.pkl'), 'rb')); BYL = pickle.load(open(C.p('forms', L, '_split.pkl'), 'rb')); T = theirs(L)
        rows = {r['word']: r for r in rd(os.path.join(C.GC, f'general_corpus_{L}.tsv'))}
        F = collections.defaultdict(dict)
        for r in rd(os.path.join(C.GC, f'form_counts_{L}.tsv.gz')): F[r['form']][r['counts_as']] = ([int(r[s]) for s in SRC], int(r['uses_with_capital']) / max(1, int(r['uses'])))
        top = max((r for r in rows.values() if ' ' not in r['word']), key=lambda r: float(r['rate_per_million']))['word']
        per = [sum(v[top][0][k] for w, v in F.items() if top in v) / float(rows[top][s]) for k, s in enumerate(SRC)]        # million words per source
        N = collections.defaultdict(lambda: [0.0] * 4); GIVE = collections.defaultdict(collections.Counter); moved = own = 0.0; tot = 0; OWNW = collections.Counter()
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
            sp = BYL.get(w); known = {y for y in list(sp['low']) + list(sp['cap']) if y} if sp else {MAP[w]} if MAP.get(w) else set()
            for o, (n, cap) in v.items():
                m0 = sum(n); tot += m0
                if len(known) > 1 and len(v) == 1 and w not in T:              # divided by the base only: as the base divides it
                    lo, up = sp['low'], sp['cap']; both = collections.Counter(lo) + collections.Counter(up)
                    for c, share in ((lo, 1 - cap), (up, cap)):
                        c = c if sum(c.values()) >= 5 else both; z = sum(c.values())
                        for y, m in c.items():
                            if y and m and share: add(y, [a * share * m / z for a in n], o)
                    own += m0; OWNW[w] += m0; continue
                if len(v) > 1 or o in known: x = o                              # divided there by the sentence, or filed alike
                elif known: x = MAP.get(w) or o
                else: x = MAP[o] if MAP.get(o) and o not in BYL else o          # a word form the games do not have
                if x != o: moved += m0
                add(x, n, o)
        out = []
        for w, n in N.items():
            if sum(GIVE[w].values()) < 40: continue
            r = sorted(a / b for a, b in zip(n, per)); rate = (r[1] + r[2]) / 2
            o = max(GIVE[w], key=lambda k: (GIVE[w][k], k))
            if w in rows and GIVE[w].get(w, 0) >= sum(GIVE[w].values()) / 2: lv = rows[w]['everyday_level']
            elif o in rows and GIVE[w][o] >= UNDER[o] / 2: lv = rows[o]['everyday_level']           # the whole row under a new name: goodie, goody
            else: lv = 'cannot tell'
            out.append((w, rate, lv, w in FW[L]))
        for w, r in rows.items():
            if ' ' in w and w not in N: out.append((w, float(r['rate_per_million'] or 0), r['everyday_level'], r['function_word'] == 'yes'))
        out.sort(key=lambda x: (-x[1], x[0])); 
        with open(C.p('steps35', f'general_rates_{L}.tsv'), 'w', encoding='utf-8', newline='') as fh:
            wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow(['word', 'rate_per_million', 'everyday_level', 'function_word'])
            for w, r, lv, fn in out: wr.writerow([w, round(r, 4), lv, 'yes' if fn else 'no'])
        # a check: words nobody moved must come out with the general corpus's own rate
        R = {w: r for w, r, lv, fn in out}; same = [w for w in N if w in rows and w in R and set(GIVE[w]) == {w} and abs(GIVE[w][w] - UNDER[w]) < 1]
        d = max((abs(R[w] - float(rows[w]['rate_per_million'])) / max(.01, float(rows[w]['rate_per_million'])), w) for w in same)
        print(L, 'rows', len(rows), '->', len(out), f'| filed under another word {100 * moved / tot:.2f} % of the uses | divided as in the games {100 * own / tot:.2f} % ({len(OWNW)} spellings) | largest difference from the table for a word nobody moved: {100 * d[0]:.2f} % ({d[1]})', flush=True)
