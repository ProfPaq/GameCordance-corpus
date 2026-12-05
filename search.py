#!/usr/bin/env python3
"""Search the corpus.

Examples:
  python3 search.py 黄金律
  python3 search.py "Golden Order" --lang en
  python3 search.py "律" --game EldenRing --file TalkMsg
  python3 search.py "^TalkMsg\\.1002$" --lang qid

The pattern is a Python regular expression. By default it is matched against
every language column; --lang limits it to one (ja, en, fr, de, or qid for
message IDs). Output is tab-separated: game, message ID, then Japanese,
English, French and German, in that order. A game carries only the languages
it has files for; the other columns are empty.
"""
import argparse
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus")
LANGS = ["ja", "en", "fr", "de"]


def collections(game_filter, file_filter):
    for game in sorted(os.listdir(ROOT)):
        gdir = os.path.join(ROOT, game)
        if not os.path.isdir(gdir) or (game_filter and not re.search(game_filter, game)):
            continue
        for fn in sorted(os.listdir(gdir)):
            if not fn.startswith("qid_"):
                continue
            name = fn[4:-4]
            if file_filter and not re.search(file_filter, name):
                continue
            yield game, gdir, name


def read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")[:-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern")
    ap.add_argument("--lang", choices=LANGS + ["qid"], help="column to match (default: all)")
    ap.add_argument("--game", help="regex on game folder name")
    ap.add_argument("--file", help="regex on file name, e.g. TalkMsg")
    ap.add_argument("-i", action="store_true", help="case-insensitive")
    ap.add_argument("--count", action="store_true", help="print hit counts per file only")
    a = ap.parse_args()
    rx = re.compile(a.pattern, re.I if a.i else 0)
    total = 0
    for game, gdir, name in collections(a.game, a.file):
        cols = {"qid": read(os.path.join(gdir, f"qid_{name}.txt"))}
        for lang in LANGS:
            cols[lang] = read(os.path.join(gdir, f"{lang}_{name}.txt")) or [""] * len(cols["qid"])
        search = [a.lang] if a.lang else ["qid"] + LANGS
        n = 0
        for i, qid in enumerate(cols["qid"]):
            if any(rx.search(cols[c][i]) for c in search):
                n += 1
                if not a.count:
                    print("\t".join([game, qid] + [cols[l][i] for l in LANGS]))
        if a.count and n:
            print(f"{game}\t{name}\t{n}")
        total += n
    print(f"# {total} hits", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # output piped into head etc.
        sys.stderr.close()
