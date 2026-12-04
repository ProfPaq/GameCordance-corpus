#!/usr/bin/env python3
"""Keyness of one game's words against a reference corpus.

Usage:
  python3 tools/keyness/keyness.py GAME LANG --ref SPEC [options]

Reference SPECs:
  bccwj:PATH            BCCWJ short-unit frequency list (TSV, NINJAL); keyed by lemma
  hermitdave:PATH       OpenSubtitles 2018 list "word count" (hermitdave/FrequencyWords)
  wordfreq:LANG         wordfreq package; counts estimated from a nominal size (--nominal)
  games:A,B,...         other games' tables in --freq (run freq.py on them first)
  games:*               every other game in --freq; games:*-A,B leaves A and B out too

Statistics per word (f1, n1 = study counts; f2, n2 = reference counts):
  G2        log-likelihood (Rayson & Garside 2000), signed: + = more frequent in the game
  LogRatio  log2 of the ratio of relative frequencies (Hardie 2014); 0.5 added to a zero count
  LRC       conservative LogRatio (Evert 2022): the end of the Clopper-Pearson interval
            nearest 0, Bonferroni-corrected over the words tested; 0 = not significant
  DIFF      %DIFF (Gabrielatos & Marchi 2011)
A word is marked key = 1 when LogRatio >= --min-lr (default 1: at least twice as frequent), G2 >= --g2 (default 15.13, p < 0.0001),
freq >= --min-freq and texts >= --min-texts. Rows are sorted key first, then by LogRatio.
Output: keyness/results/<GAME>/<LANG>__vs__<refname>.tsv
"""
import argparse, csv, math, os, re, sys
from scipy.stats import beta


def read_freq(path):
    rows = {}
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            r["freq"] = int(r["freq"]); r["texts"] = int(r["texts"])
            rows[r["word"]] = r
    return rows


def ref_hermitdave(path):
    counts = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rsplit(" ", 1)
            if len(parts) != 2:
                continue
            w = re.sub(r"[^\w]", "", parts[0].lower())
            if w and not w.isdigit():
                counts[w] = counts.get(w, 0) + int(parts[1])
    return counts, sum(counts.values())


def ref_wordfreq(lang, nominal):
    import wordfreq
    d = wordfreq.get_frequency_dict(lang)
    return {w: p * nominal for w, p in d.items()}, nominal


def ref_bccwj(path):
    """BCCWJ short-unit list (TSV). Column names are matched loosely
    (lemma / 語彙素; frequency / 頻度) so v1.0 and v1.1 both load."""
    counts = {}
    with open(path, encoding="utf-8-sig") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        cols = {c.lower(): c for c in rd.fieldnames}
        lem = next(cols[c] for c in ("lemma", "語彙素") if c in cols)
        frq = next(cols[c] for c in ("frequency", "頻度", "freq") if c in cols)
        for r in rd:
            w = r[lem].split("-")[0]
            try:
                counts[w] = counts.get(w, 0) + int(r[frq])
            except ValueError:
                continue
    return counts, sum(counts.values())


def ref_games(names, table, freqdir):
    counts = {}
    for g in names:
        for w, r in read_freq(os.path.join(freqdir, g, table + ".tsv")).items():
            counts[w] = counts.get(w, 0) + r["freq"]
    return counts, sum(counts.values())


def g2(f1, n1, f2, n2):
    e1 = n1 * (f1 + f2) / (n1 + n2)
    e2 = n2 * (f1 + f2) / (n1 + n2)
    s = 0.0
    if f1 > 0: s += f1 * math.log(f1 / e1)
    if f2 > 0: s += f2 * math.log(f2 / e2)
    v = 2 * s
    return v if f1 / n1 >= f2 / n2 else -v


def log_ratio(f1, n1, f2, n2):
    a = f1 if f1 > 0 else 0.5
    b = f2 if f2 > 0 else 0.5
    return math.log2((a / n1) / (b / n2))


def lrc(f1, n1, f2, n2, alpha):
    k, n = f1, f1 + int(round(f2))
    lo = beta.ppf(alpha / 2, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - alpha / 2, k + 1, n - k) if k < n else 1.0
    to_lr = lambda p: math.log2(p / (1 - p) * n2 / n1) if 0 < p < 1 else (math.inf if p >= 1 else -math.inf)
    l, h = to_lr(lo), to_lr(hi)
    if l > 0: return l
    if h < 0: return h
    return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game"); ap.add_argument("lang")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--freq", default="keyness/freq")
    ap.add_argument("--out", default="keyness/results")
    ap.add_argument("--g2", type=float, default=15.13)
    ap.add_argument("--min-freq", type=int, default=10)
    ap.add_argument("--min-texts", type=int, default=3)
    ap.add_argument("--min-lr", type=float, default=1.0)
    ap.add_argument("--nominal", type=float, default=1e9)
    ap.add_argument("--table", help="frequency table name, e.g. ja.orth (default: LANG)")
    a = ap.parse_args()

    kind, _, arg = a.ref.partition(":")
    if kind == "hermitdave":
        ref, n2 = ref_hermitdave(arg); refname = "opensubtitles"
    elif kind == "wordfreq":
        ref, n2 = ref_wordfreq(arg, a.nominal); refname = "wordfreq"
    elif kind == "bccwj":
        ref, n2 = ref_bccwj(arg); refname = "bccwj"
    elif kind == "games":
        table = a.table or a.lang
        if arg.startswith("*"):
            skip = set(arg[2:].split(",")) if arg.startswith("*-") else set()
            names = sorted(g for g in os.listdir(a.freq) if g != a.game and g not in skip
                           and os.path.exists(os.path.join(a.freq, g, table + ".tsv")))
            refname = "games-all" + ("-minus-" + "+".join(sorted(skip)) if skip else "")
        else:
            names = [g for g in arg.split(",") if g != a.game]
            refname = "games-" + "+".join(names)
        ref, n2 = ref_games(names, table, a.freq)
    else:
        sys.exit("unknown --ref kind: " + kind)

    study = read_freq(os.path.join(a.freq, a.game, a.table or a.lang) + ".tsv")
    n1 = sum(r["freq"] for r in study.values())
    alpha = 0.05 / max(1, len(study))  # Bonferroni over the words tested

    out = []
    for w, r in study.items():
        f1, f2 = r["freq"], ref.get(w, 0)
        G = g2(f1, n1, f2, n2)
        LR = log_ratio(f1, n1, f2, n2)
        rf1, rf2 = f1 / n1 * 1e6, f2 / n2 * 1e6
        diff = (rf1 - rf2) / rf2 * 100 if rf2 else math.inf
        key = int(LR >= a.min_lr and G >= a.g2 and f1 >= a.min_freq and r["texts"] >= a.min_texts)
        out.append([w, r["pos"], r["proper"], f1, r["texts"], round(f2, 1),
                    round(rf1, 2), round(rf2, 3), round(G, 2), round(LR, 3),
                    round(lrc(f1, n1, f2, n2, alpha), 3), round(diff, 1), key, r["cap_share"]])
    out.sort(key=lambda x: (-x[12], -x[9]))

    os.makedirs(os.path.join(a.out, a.game), exist_ok=True)
    path = os.path.join(a.out, a.game, f"{a.table or a.lang}__vs__{refname}.tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh, delimiter="\t", lineterminator="\n")
        wr.writerow([f"# study={a.game}/{a.lang} n1={n1} ref={a.ref} n2={int(n2)} "
                     f"g2>={a.g2} min_lr={a.min_lr} min_freq={a.min_freq} min_texts={a.min_texts}"])
        wr.writerow(["word", "pos", "proper", "f1", "texts", "f2", "pm1", "pm2",
                     "G2", "LogRatio", "LRC", "DIFF", "key", "cap_share"])
        wr.writerows(out)
    print(f"{path}: n1={n1} n2={int(n2)} key={sum(x[12] for x in out)} of {len(out)}")


if __name__ == "__main__":
    main()
