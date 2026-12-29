"""Trial, 12-29, of step 8 (after trial_step8.py): in which game does a shared Japanese word get another translation than in the other games?
Per Japanese word, language and member: a translation t that stands for the word in at least 5 lines there and in at least 25 % of its lines, at least 3 times the
share it has in the other members together, chance (one-sided Fisher) under 1/100,000. Function words left out. Output trial_step8_games.tsv.
Not part of the method."""
import os, csv, pickle
from scipy.stats import fisher_exact
import runs as R
C = R.C; OUT = C.p('steps35'); D = pickle.load(open(os.path.join(OUT, 'trial_step8.pkl'), 'rb')); rows = []
for L in ('en', 'fr', 'de'):
    X = R.Lang(L)
    for w, ms in D['ren'][L].items():
        N = sum(c['#'] for c in ms.values())
        tot = {}
        for c in ms.values():
            for t, n in c.items(): tot[t] = tot.get(t, 0) + n
        top = max((t for t in tot if t not in '#–' and X.content(t)), key=lambda t: tot[t], default='')
        for m, c in ms.items():
            for t, n in c.items():
                if t in '#–' or n < 5 or not X.content(t) or '〈' in t: continue
                a, b = n / c['#'], (tot[t] - n) / max(1, N - c['#'])
                if a < .25 or a < 3 * b: continue
                p = fisher_exact([[n, c['#'] - n], [tot[t] - n, N - c['#'] - tot[t] + n]], alternative='greater')[1]
                if p < 1e-5: rows.append([L, w, m, t, n, c['#'], round(a, 3), round(b, 3), top, round(c.get(top, 0) / c['#'], 3), round((tot.get(top, 0) - c.get(top, 0)) / max(1, N - c['#']), 3), f'{p:.1e}', ' '.join(u for u, ts in D['ex'][L][w, m] if t in ts)])
rows.sort(key=lambda r: (r[1], r[2], r[0]))
with open(os.path.join(OUT, 'trial_step8_games.tsv'), 'w', encoding='utf-8', newline='') as fh:
    wr = csv.writer(fh, delimiter='\t', lineterminator='\n'); wr.writerow('language ja_word member translation lines_there ja_lines_there share_there share_elsewhere usual_translation usual_share_there usual_share_elsewhere chance messages'.split()); wr.writerows(rows)
print(len(rows))
