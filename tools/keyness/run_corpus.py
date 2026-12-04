#!/usr/bin/env python3
"""Run keyness and agreement for every game in a corpus folder.

Usage: python3 tools/keyness/run_corpus.py CORPUS_DIR [--out keyness/pokemon]
           [--langs ja,en,fr,de] [--games A,B] [--skip-freq] [--config FILE|none]

Each game is compared with all other games in the folder, minus the config's
'always_exclude' and the game's own family. The default config is
pokemon_reference.json (HOME, Bank, Champions and each game's remakes and
sequels left out); --config none compares with all other games. Examples:
  python3 tools/keyness/run_corpus.py ../poke-corpus/corpus --out keyness/pokemon
  python3 tools/keyness/run_corpus.py corpus --out keyness/fromsoft --langs ja,en --config none
Writes
  <out>/freq/<Game>/<lang>.tsv, <out>/results/..., <out>/agreement/...
and <out>/summary.tsv (keywords per language; share of Japanese keywords whose
partner is key, and Spearman, per target language).
"""
import argparse, csv, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr, file=sys.stderr)
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus")
    ap.add_argument("--out", default="keyness/pokemon")
    ap.add_argument("--langs", default="ja,en,fr,de")
    ap.add_argument("--games")
    ap.add_argument("--skip-freq", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--config", default=os.path.join(HERE, "pokemon_reference.json"))
    a = ap.parse_args()

    langs = a.langs.split(",")
    cfg = {"always_exclude": [], "families": []} if a.config == "none" else \
        json.load(open(a.config, encoding="utf-8"))
    all_games = sorted(os.listdir(a.corpus))
    games = a.games.split(",") if a.games else all_games
    freq = os.path.join(a.out, "freq")

    if not a.skip_freq:
        jobs = [(g, l) for g in all_games for l in langs]
        with ThreadPoolExecutor(a.jobs) as ex:
            list(ex.map(lambda gl: run(os.path.join(HERE, "freq.py"), gl[0], gl[1], "--corpus", a.corpus,
                                       "--out", freq, "--require", a.langs), jobs))

    def exclusions(g):
        fam = next((f for f in cfg["families"] if g in f), [])
        return sorted(set(cfg["always_exclude"]) | set(fam) - {g})

    summary = []

    def one(g):
        if g in cfg["always_exclude"]:
            return None
        ex = exclusions(g)
        ref = "games:*-" + ",".join(ex) if ex else "games:*"
        res = {}
        for l in langs:
            if not os.path.exists(os.path.join(freq, g, l + ".tsv")):
                continue
            out = run(os.path.join(HERE, "keyness.py"), g, l, "--ref", ref, "--freq", freq,
                      "--out", os.path.join(a.out, "results"))
            if out:
                res[l] = out.split(":")[0]
        row = {"game": g, "excluded": " ".join(exclusions(g))}
        for l, p in res.items():
            with open(p, encoding="utf-8") as fh:
                fh.readline()
                row[f"{l}_keywords"] = sum(r["key"] == "1" for r in csv.DictReader(fh, delimiter="\t"))
        if "ja" in res:
            for t in langs:
                if t == "ja" or t not in res:
                    continue
                out = run(os.path.join(HERE, "agree.py"), g, res["ja"], res[t], "--tgt", t,
                          "--corpus", a.corpus, "--out", os.path.join(a.out, "agreement"))
                for line in out.splitlines():
                    if line.startswith("ja:"):
                        row[f"ja-{t}_partner_key"] = line.rsplit("(", 1)[1].rstrip(")")
                    if line.startswith("spearman"):
                        row[f"ja-{t}_spearman"] = line.rsplit("=", 1)[1].strip()
        print(g, "done", file=sys.stderr)
        return row

    with ThreadPoolExecutor(a.jobs) as ex:
        summary = [r for r in ex.map(one, games) if r]

    cols = ["game"] + [f"{l}_keywords" for l in langs] + \
           [f"ja-{t}_{k}" for t in langs if t != "ja" for k in ("partner_key", "spearman")] + ["excluded"]
    path = os.path.join(a.out, "summary.tsv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n", restval="")
        w.writeheader(); w.writerows(summary)
    print(path)


if __name__ == "__main__":
    main()
