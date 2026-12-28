"""The keyword and lockword runs of drafts/proposed-method.md, and the counts they read, for steps 3-5 on all of
PokéCorpus (load.py's corpus_<lang>.pkl.gz, others.py's counts of the other franchises, the general corpus of step 2).

Rules (rulebook 5.9a and the method; the trial of 12-25, research/method-trial-steps-3-5.md, fixed the readings marked
CHOICE there, and they are kept):
- Key (general rule): G2 >= 15.13, Log Ratio >= 1, at least 2 occurrences from at least 2 users; fewer is "cannot tell".
- Lockword (L2, L3, L4): 1. common enough: an even spread gives at least half the members an expected use of 1 or more,
  else "cannot tell"; 2. spread: the share of members that use it is at least 0.8 of what an even spread gives
  (1 - e^-expected, averaged); 3. same rate: for every member, the 95 % interval of its rate against the rest
  (conditional binomial, Clopper-Pearson) lies inside Log Ratio -0.5 to +0.5 (CHOICE of the trial). L1: 1 and 2 only.
- K1 reference size: 40 million words (method: two sources' worth); Japanese rows of the general corpus are summed over
  parts of speech, the marks taken from the most frequent row (CHOICE of the trial).
- K5 (type keyness rules of the rulebook, 12-20/12-22): units are evolution lines (Pokédex) or moves (single-type moves,
  the eight moves that changed type left out); a word counts once per unit, over all the unit's entries; units in 10
  bands by how many different words they use; key: at least 3 units of the type, Mantel-Haenszel rate ratio >= 2, exact
  chance (labels shuffled within bands) under 1/1000; 1/1000 to 1/100 is the second list."""
import os, re, sys, gzip, pickle, collections, csv, json, math
import numpy as np
from scipy.stats import beta as _beta
from scipy.special import gammaln
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
NREF = 40e6
REFJSON = json.load(open(os.path.join(C.REPO, 'tools', 'keyness', 'pokemon_reference.json'), encoding='utf-8'))
EXCL = set(REFJSON['always_exclude'])
FAMILY = {}
for fam in REFJSON['families']:
    for g in fam: FAMILY[g] = set(fam) - {g}
TYPES = ['Normal', 'Fire', 'Water', 'Grass', 'Electric', 'Ice', 'Fighting', 'Poison', 'Ground', 'Flying', 'Psychic', 'Bug',
         'Rock', 'Ghost', 'Dragon', 'Dark', 'Steel', 'Fairy']
CHANGED = {2, 16, 28, 44, 174, 186, 204, 236}
STORY = ('dex', 'item', 'description', 'dialogue')
KINDS = ('dex', 'item', 'description', 'dialogue', 'move')
isname = lambda w: '〈' in w

# ---------------- statistics ----------------
def g2v(f1, n1, f2, n2):
    f1 = np.asarray(f1, float); f2 = np.asarray(f2, float)
    tot = f1 + f2; e1 = n1 * tot / (n1 + n2); e2 = n2 * tot / (n1 + n2)
    with np.errstate(divide='ignore', invalid='ignore'):
        a = np.where(f1 > 0, f1 * np.log(np.where(f1 > 0, f1, 1) / np.where(e1 > 0, e1, 1)), 0.0)
        b = np.where(f2 > 0, f2 * np.log(np.where(f2 > 0, f2, 1) / np.where(e2 > 0, e2, 1)), 0.0)
    s = 2 * (a + b)
    return np.where(f1 / n1 >= f2 / n2, s, -s)
def lrv(f1, n1, f2, n2):
    f1 = np.asarray(f1, float); f2 = np.asarray(f2, float)
    return np.log2((np.where(f1 > 0, f1, .5) / n1) / (np.where(f2 > 0, f2, .5) / n2))
def keyv(f1, n1, f2, n2, users):
    """'key' / 'not' / 'cannot' per word (arrays)."""
    f1 = np.asarray(f1, float); users = np.asarray(users); f2 = np.asarray(f2, float)
    with np.errstate(invalid='ignore'):
        k = (g2v(f1, n1, np.nan_to_num(f2), n2) >= 15.13) & (lrv(f1, n1, np.nan_to_num(f2), n2) >= 1)
    return np.where((f1 < 2) | (users < 2) | np.isnan(f2), 'cannot', np.where(k, 'key', 'not'))
def key1(f1, n1, f2, n2, users): return str(keyv([f1], n1, [f2], n2, [users])[0])
def low_end(f1, n1, f2, n2, min_expected=3):
    """Used less than expected: the reference predicts min_expected uses in a text of the target's length (else
    'cannot'), and the target uses it at most half as often (Log Ratio <= -1)."""
    exp = f2 / n2 * n1
    if exp < min_expected: return 'cannot'
    return 'less' if lrv([f1], n1, [f2], n2)[0] <= -1 else 'not'

def lockv(X, n, three=True):
    """X: words x members counts; n: member sizes. Returns 'locked'/'not'/'cannot' (three conditions) or
    'spread'/'not spread'/'cannot tell' (three=False: conditions 1 and 2, L1)."""
    X = np.asarray(X, float); n = np.asarray(n, float); N = n.sum(); M = len(n)
    tot = X.sum(1)
    e = tot[:, None] * n[None, :] / N
    c1 = ((e >= 1).sum(1) >= M / 2) & (tot > 0)
    exp_share = (1 - np.exp(-e)).sum(1) / M
    c2 = (X > 0).sum(1) / M >= 0.8 * exp_share
    if not three:
        return np.where(~c1, 'cannot tell', np.where(c2, 'spread', 'not spread'))
    res = np.where(~c1, 'cannot', np.where(~c2, 'not', 'check'))
    idx = np.where(res == 'check')[0]
    if len(idx):
        k = X[idx]; K = np.repeat(tot[idx][:, None], M, 1)
        with np.errstate(divide='ignore', invalid='ignore'):
            lo = np.where(k > 0, _beta.ppf(.025, np.maximum(k, 1e-9), K - k + 1), 0.0)
            hi = np.where(k < K, _beta.ppf(.975, k + 1, np.maximum(K - k, 1e-9)), 1.0)
            odds = (N - n) / n
            rlo = lo / (1 - lo) * odds[None, :]
            rhi = np.where(hi < 1, hi / (1 - hi), np.inf) * odds[None, :]
            ok = (lo > 0) & np.isfinite(rhi) & (np.log2(np.where(rlo > 0, rlo, 1e-300)) >= -0.5) & (np.log2(rhi) <= 0.5)
        res[idx] = np.where(ok.all(1), 'locked', 'not')
    return res
def lock_words(words, members, three=True):
    names = sorted(members); n = [sum(members[m].values()) for m in names]
    if not words: return {}
    X = np.array([[members[m].get(w, 0) for m in names] for w in words], float)
    return dict(zip(words, lockv(X, n, three)))
def lock_group(words, members, three=True):
    names = sorted(members); n = [sum(members[m].values()) for m in names]
    X = np.array([[sum(members[m].get(w, 0) for w in words) for m in names]], float)
    return str(lockv(X, n, three)[0])

# K5: exact conditional test within bands (rebuild5.py)
def _lbin(n, k): return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)
def band_pmf(Nb, Kb, n, logpsi):
    lo, hi = max(0, n - (Nb - Kb)), min(n, Kb)
    ks = np.arange(lo, hi + 1)
    lw = _lbin(Kb, ks) + _lbin(Nb - Kb, n - ks) + ks * logpsi
    w = np.exp(lw - lw.max()); w /= w.sum()
    pmf = np.zeros(hi + 1); pmf[ks] = w
    return pmf
def dist(per, logpsi):
    d = np.array([1.0])
    for Nb, Kb, n in per:
        if n == 0: continue
        d = np.convolve(d, band_pmf(Nb, Kb, n, logpsi))
    return d
def mh(per, kvec):
    num = sum(k * (Nb - Kb) / Nb for (Nb, Kb, n), k in zip(per, kvec))
    den = sum((n - k) * Kb / Nb for (Nb, Kb, n), k in zip(per, kvec))
    return num / den if den > 0 else float('inf')
class K5:
    """One type's K5 comparison: keys (side, unit), their word sets, 10 bands."""
    def __init__(self, docs):
        self.keys = sorted(docs); self.y = np.array([k[0] for k in self.keys], np.int8)
        nv = np.array([len(docs[k]) for k in self.keys]); self.band = np.empty(len(self.keys), int)
        for b, idx in enumerate(np.array_split(np.argsort(nv, kind='stable'), 10)): self.band[idx] = b
        self.NB = [(int((self.band == b).sum()), int(self.y[self.band == b].sum())) for b in range(10)]
        self.users = collections.defaultdict(list)
        for i, k in enumerate(self.keys):
            for w in docs[k]: self.users[w].append(i)
    def test(self, idx):
        """(result, units of the type, MH ratio, p): result key / second (1/1000 to 1/100) / not / cannot."""
        idx = np.array(sorted(set(idx)))
        if len(idx) == 0: return ('cannot', 0, None, None)
        f1 = int(self.y[idx].sum())
        if f1 < 3: return ('cannot' if f1 > 0 else 'not', f1, None, None)
        nb = np.bincount(self.band[idx], minlength=10); kb = np.bincount(self.band[idx][self.y[idx] == 1], minlength=10)
        per = [(self.NB[b][0], self.NB[b][1], int(nb[b])) for b in range(10)]
        ratio = mh(per, kb)
        if ratio < 2: return ('not', f1, ratio, None)
        p = float(dist(per, 0.0)[f1:].sum())
        return ('key' if p < 1e-3 else 'second' if p < 1e-2 else 'not', f1, ratio, p)
    def word(self, w): return self.test(self.users.get(w, []))
    def group(self, words):
        s = set()
        for w in words: s.update(self.users.get(w, []))
        return self.test(s)

# ---------------- general corpus ----------------
# (new, 12-26) English, French and German rates come from general_rates.py: the general corpus's own counts per word form,
# filed under the base's dictionary forms, so that both sides of every comparison file a word the same way (German oft
# stood under Ofen, machen under mach). Japanese: the general corpus's table.
# Set aside besides the function words: the English clitic letters (it's, don't, you're, I'd, I'll, I'm), which the
# general corpus's tokenizer cuts off and counts as content words.
SETASIDE_EXTRA = {'en': {'s', 't', 're', 'd', 'll', 'm'}}
LATIN = re.compile(r'[A-Za-zÀ-ÿ]+')
def load_gc(L):
    t = {}; tot = collections.Counter()
    own = L != 'ja'
    sp = {} if own else {r['form']: r['counts_as'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'word_forms_ja.tsv'), encoding='utf-8'), delimiter='\t')
                         if r['reason'] == 'spelling'}                                 # (12-27) one word, two spellings, as ja_fixes.py files them
    seen = collections.defaultdict(set)
    f = C.p('steps35', f'general_rates_{L}.tsv') if own else os.path.join(C.GC, 'general_corpus_ja.tsv')
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        rate = float(r['rate_per_million'] or 0); w = r['word']
        w = sp.get(w, w)
        if L == 'ja' and w in ('的', '性') and any(v == '名詞' for v in r.values()): w += '/noun'; r['function_word'] = 'no'      # (new, 12-28) mato, saga
        if L == 'ja' and LATIN.fullmatch(w): w = w.upper()          # (12-27) as ja_fixes.py files them: TRADE for Trade and trade
        tot[w] += rate
        seen[w].add(r['function_word'])
        if w not in t or rate > t[w][0]:
            t[w] = (rate, r['everyday_level'], r['function_word'] == 'yes')
    out = {w: (tot[w],) + v[1:] for w, v in t.items()}
    both_ja = {w for w, x in seen.items() if len(x) > 1} if L == 'ja' else set()
    if L == 'ja' and os.path.exists(C.p('manifest', 'ja_read_as_names.tsv')):     # (12-27) 花園 stands under the name ハナゾノ in the general corpus
        for r in csv.DictReader(open(C.p('manifest', 'ja_read_as_names.tsv'), encoding='utf-8'), delimiter='\t'):
            w, k = r['word'], r['name']
            if int(r['uses_as_name']) > int(r['uses_as_word']) and k in out:
                a = out.get(w, (0, 'absent', False)); out[w] = (a[0] + out[k][0], out[k][1] if out[k][0] > a[0] else a[1], a[2])
    if L == 'ja':
        # (12-27) 炎 (honō, flame) has a row as a noun and one as a suffix (-en), about as frequent: the general corpus cannot say which it is.
        # Where a word has rows of both kinds, the base's own uses decide (sounds.py, 'part of speech'). The mark of the most frequent row
        # had set aside 炎, 目 (me, eye), 家 (ie, house), 店 (mise, shop), 鋼 (hagane, steel) and some 40 other nouns.
        meant = {r['word'] for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'ja_content_words.tsv'), encoding='utf-8'), delimiter='\t')}
        for w in (both_ja & out.keys()) | (meant & out.keys()): out[w] = out[w][:2] + (False,)
    for w in SETASIDE_EXTRA.get(L, ()): out[w] = (out.get(w, (0, 'cannot tell'))[0], out.get(w, (0, 'cannot tell', False))[1], True)
    return out
# (new, 12-26) No keywords, so not counted among the words with a content meaning (rulebook 5.9a: "Interjections and other
# onomatopoeia are not keywords"): the interjections, cries and noises sounds.py lists, and single letters.
def load_sounds(L):
    f = C.p('manifest', f'sounds_{L}.tsv')
    return {r['word'] for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t')}
LETTER = re.compile(r'[A-Za-zà-öø-ÿœßа-я]|[\u3041-\u3096\u30a1-\u30fa][ーっッゃゅょャュョぁぃぅぇぉァィゥェォ]*')

_CT = {}
def content(L, w):
    """Lang.content without the counts (mirrors.py, rescue.py)"""
    if L not in _CT: _CT[L] = (load_gc(L), load_sounds(L))
    gc, so = _CT[L]
    return bool(w) and not isname(w) and not gc.get(w, (0, '', False))[2] and w not in so and not LETTER.fullmatch(w)

# ---------------- the counts of one language ----------------
class Lang:
    def __init__(self, L):
        self.L = L
        d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz')))
        self.games = d['games']; self.load_stat = d['stat']; recs = d['recs']
        self.GC = load_gc(L); self.SOUNDS = load_sounds(L)
        o = pickle.load(gzip.open(os.environ.get('OTHERS_COUNTS') or C.p('others', 'counts.pkl.gz')))[L]
        self.OTH = {fr: c for fr, (c, n) in o.items() if n}
        self.O = collections.Counter()
        for c in self.OTH.values(): self.O.update(c)
        self.NO = sum(self.O.values())
        F = collections.Counter(); U = collections.defaultdict(set)
        G = collections.defaultdict(collections.Counter); GU = collections.defaultdict(lambda: collections.defaultdict(set))
        KF = collections.defaultdict(collections.Counter); KU = collections.defaultdict(lambda: collections.defaultdict(set))
        KG = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # kind -> game -> Counter (kept)
        TY = collections.defaultdict(collections.Counter)    # (kind, T) -> Counter (kept)
        TYG = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # (kind, T) -> game -> Counter
        MEM = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # (kind, T) -> member -> Counter
        MEME = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))  # entries
        ENT = {'dex': [], 'move': []}   # every entry with a subject: (unit, types, set of words)
        self.n_msgs = collections.Counter()
        for uid, gi, k, u, s, ty, ws, kept in recs:
            g = self.games[gi]
            if ty is not None and '' in ty: ty = None   # Shadow moves of Colosseum and XD: no type
            if k in ENT and s and ty: ENT[k].append((u, ty, frozenset(ws)))
            if not kept: continue
            self.n_msgs[k] += 1
            KF[k].update(ws); KG[k][g].update(ws)
            for w in set(ws): KU[k][w].add(u)
            if k in STORY:
                F.update(ws); G[g].update(ws)
                for w in set(ws): U[w].add(u); GU[g][w].add(u)
            if k in ENT and s and ty:
                for T in ty:
                    TY[(k, T)].update(ws); TYG[(k, T)][g].update(ws); MEM[(k, T)][u].update(ws)
                    for w in set(ws): MEME[(k, T)][u][w].add(uid)
        self.F, self.U, self.G, self.GU, self.KF, self.KU, self.KG = F, U, G, GU, KF, KU, KG
        self.TY, self.TYG, self.MEM, self.MEME, self.ENT = TY, TYG, MEM, MEME, ENT
        self.N = sum(F.values())
        self.L3M = {g: G[g] for g in self.games if g not in EXCL and sum(G[g].values()) > 0}
        self.L4M = dict(self.OTH); self.L4M['Pokémon'] = F
        self._k5 = {}
    # word properties
    def gcrate(self, w):
        r = self.GC.get(w, (0, 'absent', False))[0]
        return r if r is not None else float('nan')
    def level(self, w): return self.GC.get(w, (0, 'absent', False))[1]
    def setaside(self, w): return self.GC.get(w, (0, '', False))[2] or w in self.SOUNDS or bool(LETTER.fullmatch(w))
    def content(self, w): return bool(w) and not isname(w) and not self.setaside(w)
    # K5 comparisons
    def k5(self, kind, T):
        if (kind, T) not in self._k5:
            docs = {}
            for u, ty, ws in self.ENT[kind]:
                if kind == 'dex':
                    side = 1 if T in ty else 0
                else:
                    num = int(u.split('-')[1])
                    if num in CHANGED: continue
                    side = 1 if ty == {T} else (0 if T not in ty else None)
                    if side is None: continue
                docs.setdefault((side, u), set()).update(ws)
            self._k5[(kind, T)] = K5(docs)
        return self._k5[(kind, T)]
    # reference of K3
    def k3_ref(self, g):
        ref = collections.Counter()
        for h in self.L3M:
            if h != g and h not in FAMILY.get(g, ()): ref.update(self.G[h])
        return ref
