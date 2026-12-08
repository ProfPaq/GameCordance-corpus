#!/usr/bin/env python3
"""Sum the frequency tables of several games into one table, for franchise keyness.

Usage:
  python3 tools/keyness/aggregate.py FREQ_DIR NAME [--exclude A,B] [--tables ja,en,fr,de]

Writes FREQ_DIR/NAME/<table>.tsv with the summed counts of every other game folder
in FREQ_DIR (minus --exclude). `texts` is summed too; cap_share is weighted by count.
Run keyness.py on NAME afterwards, e.g. against a general reference corpus.
"""
import argparse, csv, os
from collections import defaultdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("freq")
    ap.add_argument("name")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--tables", default="ja,en,fr,de")
    a = ap.parse_args()
    skip = {x for x in a.exclude.split(",") if x} | {a.name}
    games = sorted(g for g in os.listdir(a.freq)
                   if os.path.isdir(os.path.join(a.freq, g)) and g not in skip)
    os.makedirs(os.path.join(a.freq, a.name), exist_ok=True)
    for t in a.tables.split(","):
        agg = defaultdict(lambda: {"pos": "", "proper": "0", "freq": 0, "texts": 0, "cap": 0.0})
        used = 0
        for g in games:
            path = os.path.join(a.freq, g, t + ".tsv")
            if not os.path.exists(path):
                continue
            used += 1
            with open(path, encoding="utf-8") as fh:
                for r in csv.DictReader(fh, delimiter="\t"):
                    x = agg[r["word"]]
                    n = int(r["freq"])
                    x["freq"] += n
                    x["texts"] += int(r["texts"])
                    x["cap"] += float(r.get("cap_share") or 0) * n
                    x["pos"] = x["pos"] or r.get("pos", "")
                    if r.get("proper") == "1":
                        x["proper"] = "1"
        out = os.path.join(a.freq, a.name, t + ".tsv")
        with open(out, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["word", "pos", "proper", "freq", "texts", "cap_share"])
            for k, x in sorted(agg.items(), key=lambda kv: -kv[1]["freq"]):
                w.writerow([k, x["pos"], x["proper"], x["freq"], x["texts"],
                            round(x["cap"] / x["freq"], 3) if x["freq"] else 0])
        print(f"{out}: {used} games, {len(agg)} words")


if __name__ == "__main__":
    main()
