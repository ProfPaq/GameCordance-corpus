#!/usr/bin/env python3
"""Do the keywords of two languages of one game agree?

Usage:
  python3 tools/keyness/agree.py GAME SRC_RESULT TGT_RESULT [--src ja] [--tgt en]

SRC_RESULT and TGT_RESULT are keyness.py outputs for the same game against
comparable references (e.g. both against the other games). Each keyword of each
language is linked to the word in the other language that co-occurs with it in
the most aligned messages, scored by Dice (2·both / (src msgs + tgt msgs)), over
messages that ship in both languages. Links need at least --min-co shared messages.

Writes keyness/agreement/<GAME>/<src>-<tgt>__<refname>.tsv (one row per keyword of
either language, with its partner and whether the partner is key too) and prints:
  coverage  share of keywords whose partner is also key in the other language
  spearman  rank correlation of LogRatio between linked pairs (both directions pooled)
"""
import argparse, collections, csv, os, sys
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(__file__))
from freq import clean, tokens_ja, tokens_latin  # noqa: E402


def read_result(path):
    with open(path, encoding="utf-8") as fh:
        header = fh.readline().strip("# \n")
        rows = {r["word"]: r for r in csv.DictReader(fh, delimiter="\t")}
    return header, rows


def aligned_messages(gdir, src, tgt):
    names = sorted(f[len(src) + 1:-4] for f in os.listdir(gdir) if f.startswith(src + "_"))
    for name in names:
        ps, pt = (os.path.join(gdir, f"{l}_{name}.txt") for l in (src, tgt))
        if not os.path.exists(pt):
            continue
        a = open(ps, encoding="utf-8").read().split("\n")
        b = open(pt, encoding="utf-8").read().split("\n")
        for x, y in zip(a, b):
            x, y = x.strip(), y.strip()
            if x in ("", "%null%") or y in ("", "%null%") or "ローカライズテスト" in x + y:
                continue
            yield x, y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game"); ap.add_argument("src_result"); ap.add_argument("tgt_result")
    ap.add_argument("--src", default="ja"); ap.add_argument("--tgt", default="en")
    ap.add_argument("--corpus", default="corpus")
    ap.add_argument("--out", default="keyness/agreement")
    ap.add_argument("--min-co", type=int, default=3)
    a = ap.parse_args()

    hs, rs = read_result(a.src_result)
    ht, rt = read_result(a.tgt_result)
    keys_s = {w for w, r in rs.items() if r["key"] == "1"}
    keys_t = {w for w, r in rt.items() if r["key"] == "1"}

    toks = {}
    for lang in (a.src, a.tgt):
        if lang == "ja":
            import fugashi
            tagger = fugashi.Tagger()
            toks[lang] = lambda t, tg=tagger: {w for w, *_ in tokens_ja(clean(t), tg)}
        else:
            toks[lang] = lambda t: {w for w, *_ in tokens_latin(clean(t))}

    df_s, df_t = collections.Counter(), collections.Counter()
    co_st = collections.defaultdict(collections.Counter)  # src key -> tgt word
    co_ts = collections.defaultdict(collections.Counter)  # tgt key -> src word
    for x, y in aligned_messages(os.path.join(a.corpus, a.game), a.src, a.tgt):
        S, T = toks[a.src](x), toks[a.tgt](y)
        df_s.update(S); df_t.update(T)
        for w in S & keys_s:
            co_st[w].update(T)
        for v in T & keys_t:
            co_ts[v].update(S)

    def best(word, co, df_self, df_other):
        cands = [(2 * c / (df_self[word] + df_other[o]), c, o) for o, c in co[word].items() if c >= a.min_co]
        return max(cands) if cands else None

    rows, pairs = [], []
    for direction, keys, co, dfa, dfb, ra, rb, la, lb in (
            ("src", keys_s, co_st, df_s, df_t, rs, rt, a.src, a.tgt),
            ("tgt", keys_t, co_ts, df_t, df_s, rt, rs, a.tgt, a.src)):
        for w in sorted(keys, key=lambda k: -float(ra[k]["LogRatio"])):
            b = best(w, co, dfa, dfb)
            if b:
                dice, c, o = b
                okey = rb.get(o, {}).get("key", "0")
                olr = rb.get(o, {}).get("LogRatio", "")
                if olr != "":
                    pairs.append((float(ra[w]["LogRatio"]), float(olr)))
            else:
                dice, c, o, okey, olr = "", "", "", "", ""
            rows.append([la, w, ra[w]["proper"], ra[w]["f1"], ra[w]["LogRatio"], lb, o,
                         round(dice, 3) if dice != "" else "", c, olr, okey])

    linked = [r for r in rows if r[6] != ""]
    agree = [r for r in linked if r[10] == "1"]
    rho = spearmanr([p[0] for p in pairs], [p[1] for p in pairs]).statistic if len(pairs) > 2 else float("nan")

    refname = os.path.basename(a.src_result).split("__vs__")[1][:-4]
    os.makedirs(os.path.join(a.out, a.game), exist_ok=True)
    path = os.path.join(a.out, a.game, f"{a.src}-{a.tgt}__{refname}.tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([f"# {a.src}: {hs}"]); w.writerow([f"# {a.tgt}: {ht}"])
        w.writerow([f"# keywords={len(rows)} linked={len(linked)} partner_key={len(agree)} "
                    f"coverage={len(agree)/max(1,len(linked)):.3f} spearman={rho:.3f} min_co={a.min_co}"])
        w.writerow(["lang", "word", "proper", "f1", "LogRatio", "partner_lang", "partner",
                    "dice", "co_msgs", "partner_LogRatio", "partner_key"])
        w.writerows(rows)
    for lang in (a.src, a.tgt):
        sub = [r for r in linked if r[0] == lang]
        ag = sum(r[10] == "1" for r in sub)
        print(f"{lang}: {len([r for r in rows if r[0]==lang])} keywords, {len(sub)} linked, "
              f"{ag} partners key ({ag/max(1,len(sub)):.1%})")
    print(f"spearman (LogRatio, linked pairs) = {rho:.3f}\n{path}")


if __name__ == "__main__":
    main()
