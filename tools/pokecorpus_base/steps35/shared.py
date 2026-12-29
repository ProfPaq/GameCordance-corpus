"""L3 since 12-29: which words does the whole franchise share? (method, "Lockword runs"; user, 12-29: "Agreed.")
- Members: the main-series games (user, 12-29: "Leave these out, since they're in some way exceptional within the franchise."; "Yeah, let's take out Legends:
  Z-A."). Games that share most of their text are one member (FAM). A member's text is its whole story and lore text, a repeated line once.
- Counted in pieces: the text of a member is cut, in the order of the files, into pieces of 200 words; p is the share of pieces with the word, and
  -ln(1-p) its rate. So a word that one scene repeats counts once or twice, not a hundred times.
- shared (written "locked" in the tables): every member has the word, and at most MAXLOW members use it clearly less than the member in the middle (the whole
  95 % margin below 2^-0.5 of the median rate). Using it more does not count against it: that shows in step 4.1.
- not, and not shared: also a word so scarce in the member in the middle that lower use could not be seen (contest, rocket): FLOOR.
- cannot: too rare in all the text together to judge.
- steady (a mark on a shared word, Claude's): in at least 0.8 of the members the whole margin lies within 2^-0.5 to 2^0.5 of the other members' rate.
- inputs/joined_meanings.tsv: words that count together as one meaning here (user, 12-29, battle and fight); each of them gets the result of the whole.
FLOOR (Claude's): in at least half of the members, a quarter of the rate in question would come out clearly lower."""
import os, csv, gzip, pickle, collections
import numpy as np
import runs as R
C = R.C; SIZE = 200; MAXLOW = 2
OUT_ = set('Sleep Stadium Ranch DreamRadar TCGPocket Box UNITE Colosseum XD BattleRevolution Stadium2 Pokopia LegendsArceus LegendsZA HOME Bank Champions'.split())
FAM = {'Yellow': 'RedBlue', 'Crystal': 'GoldSilver', 'Emerald': 'RubySapphire', 'Platinum': 'DiamondPearl', 'BrilliantDiamondShiningPearl': 'DiamondPearl', 'UltraSunUltraMoon': 'SunMoon'}
def _lam(x, n):
    p = (x + .5) / (n + 1); l = -np.log(1 - p); return l, np.sqrt(p / ((1 - p) * n * l * l)) / np.log(2)
class Shared:
    def __init__(self, L):
        d = pickle.load(gzip.open(C.p('steps35', f'corpus_{L}.pkl.gz'))); seen = collections.defaultdict(set); buf = collections.defaultdict(list); self.P = collections.defaultdict(list)
        for uid, gi, k, u, s, ty, ws, kept in d['recs']:
            g = d['games'][gi]
            if k not in R.STORY or g in OUT_: continue
            m = FAM.get(g, g); t = tuple(ws)
            if t in seen[m]: continue
            seen[m].add(t)
            for w in ws:
                buf[m].append(w)
                if len(buf[m]) == SIZE: self.P[m].append(frozenset(buf[m])); buf[m] = []
        self.names = sorted(self.P); self.n = np.array([len(self.P[m]) for m in self.names], float); self.C = [collections.Counter(w for p in self.P[m] for w in p) for m in self.names]
        self.JOIN = {w: frozenset(r['words'].split()) for r in csv.DictReader(open(os.path.join(C.HERE, 'inputs', 'joined_meanings.tsv'), encoding='utf-8'), delimiter='\t') if r['language'] == L for w in r['words'].split()}
    def row(self, words):
        ws = set(words)
        return [c.get(next(iter(ws)), 0) for c in self.C] if len(ws) == 1 else [sum(not ws.isdisjoint(p) for p in self.P[m]) for m in self.names]
    def seen_low(self, rate):
        """per word: would a member with a quarter of this rate come out clearly lower, in at least half of the members?"""
        l, se = _lam((1 - np.exp(-rate[:, None] / 4)) * self.n, self.n)
        return ((np.log2(l / rate[:, None]) + 1.96 * se) < -.5).sum(1) >= len(self.n) / 2
    def results(self, groups):
        """groups: lists of words, each counted as one. Returns (result, members that use it clearly less, clearly more, steady)"""
        X = np.array([self.row(g) for g in groups], float); n = self.n; l, se = _lam(X, n); med = np.median(l, 1); r = np.log2(l / med[:, None])
        low = r + 1.96 * se < -.5; high = r - 1.96 * se > .5
        allr = -np.log(1 - (X.sum(1) + .5) / (n.sum() + 1)); can = self.seen_low(allr); floor = self.seen_low(med)
        ok = can & floor & (X > 0).all(1) & (low.sum(1) <= MAXLOW)
        o, so = _lam(X.sum(1)[:, None] - X, n.sum() - n); lr = np.log2(l / o); e = 1.96 * np.sqrt(se ** 2 + so ** 2); steady = ok & (((lr - e >= -.5) & (lr + e <= .5)).mean(1) >= .8)
        N = self.names
        return [('locked' if ok[i] else 'not' if can[i] else 'cannot', [N[j] for j in np.where(low[i])[0]], [N[j] for j in np.where(high[i])[0]], bool(steady[i])) for i in range(len(groups))]
    def words(self, words): return dict(zip(words, self.results([self.JOIN.get(w, (w,)) for w in words])))
