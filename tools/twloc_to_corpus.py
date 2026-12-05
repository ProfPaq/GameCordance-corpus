#!/usr/bin/env python3
"""Total War games: loc TSV (RPFM export) -> corpus files.

Usage: python3 tools/twloc_to_corpus.py OUT_DIR TSV [--lang en]

Source: Frodo45127/total_war_translation_hub, <game>/vanilla_english.tsv (the
game's English localisation as key / text / tooltip rows). For French or German,
export the game's own .loc files to TSV with RPFM and run again with --lang fr or
--lang de into the same OUT_DIR: rows are matched by loc key, so every language
must be run against the same key list (the English run writes qid_ files; later
runs fill their language for those keys and leave unknown keys out).

Message ID = the loc key (<table>_<field>_<row key>). Files are grouped by the
key's first word (character, diplomacy, effects, missions, names ...); groups
with fewer than 500 keys go into Other. Empty texts are dropped.
"""
import argparse, os, collections


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("tsv"); ap.add_argument("--lang", default="en")
    a = ap.parse_args()
    rows = {}
    with open(a.tsv, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or line.startswith("key\t"):
                continue
            p = line.rstrip("\n").split("\t")
            if len(p) >= 2 and p[1].strip():
                rows[p[0]] = p[1].replace("\r", "")
    os.makedirs(a.out, exist_ok=True)
    if a.lang == "en":
        groups = collections.defaultdict(list)
        for k in rows:
            groups[k.split("_")[0]].append(k)
        files = collections.defaultdict(list)
        for g, ks in groups.items():
            files[g.capitalize() if len(ks) >= 500 else "Other"].extend(ks)
        for name, ks in sorted(files.items()):
            ks.sort()
            for pre, col in (("qid", ks), ("en", [rows[k] for k in ks])):
                with open(os.path.join(a.out, f"{pre}_{name}.txt"), "w", encoding="utf-8") as fh:
                    fh.write("".join(x + "\n" for x in col))
        print(a.out, len(rows), "keys in", len(files), "files")
    else:
        n = 0
        for fn in sorted(os.listdir(a.out)):
            if fn.startswith("qid_"):
                ks = open(os.path.join(a.out, fn), encoding="utf-8").read().split("\n")[:-1]
                n += sum(k in rows for k in ks)
                with open(os.path.join(a.out, f"{a.lang}_{fn[4:]}"), "w", encoding="utf-8") as fh:
                    fh.write("".join(rows.get(k, "") + "\n" for k in ks))
        print(a.out, a.lang, n, "of", len(rows), "keys matched")


if __name__ == "__main__":
    main()
