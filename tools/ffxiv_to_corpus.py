#!/usr/bin/env python3
"""Final Fantasy XIV: SaintCoinach raw-exd CSVs -> corpus files.

Usage: python3 tools/ffxiv_to_corpus.py OUT_DIR SRC_DIR

SRC_DIR is a checkout of infsein/ffxiv-datamining-mixed with the ja, en, fr and
de folders (same CSV format as xivapi/ffxiv-datamining: row 1 column numbers,
row 2 column names, row 3 types, then one row per key).

Corpus files:
- Script folders (quest, cut_scene, custom, dungeon, raid ...): one file set per
  folder, quest split by its numbered subfolder (Quest_000 ...). Message ID =
  the text label in the file (TEXT_CLSALC502_02065_SEQ_01 ...).
- Root sheets (Item, Quest, Achievement, PlaceName ...): one file set per sheet
  with text columns; message ID = <Sheet>.<row key>.<column name>.

Dropped: rows empty in every language, and rows identical in all four languages
(internal labels, file paths, numbers). <SoftHyphen/> is removed; other tags
(<If(PlayerParameter(4))> gendered forms, <Sheet(...)/>, <Emphasis> ...) are kept.
Line breaks become a literal \\n.
"""
import csv, glob, os, re, sys

LANGS = ["ja", "en", "fr", "de"]
csv.field_size_limit(10 ** 8)


def clean(s):
    s = s.replace("<SoftHyphen/>", "").replace("\r", "")
    return s.replace("\n", "\\n")


def load(path):
    if not os.path.exists(path):
        return None, {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        try:
            next(r); names = next(r); types = next(r)
        except StopIteration:
            return None, {}
        return (names, types), {row[0]: row for row in r if row}


def keep(vals):
    v = [x for x in vals if x]
    return bool(v) and not (len(v) == len(vals) and len(set(vals)) == 1)


def write(out, name, rows):
    if not rows:
        return 0
    for i, pre in enumerate(["qid"] + LANGS):
        with open(os.path.join(out, f"{pre}_{name}.txt"), "w", encoding="utf-8") as fh:
            fh.write("".join(r[i] + "\n" for r in rows))
    return len(rows)


def script_files(src, rel_files):
    rows = []
    for rel in rel_files:
        data = {l: load(os.path.join(src, l, rel))[1] for l in LANGS}
        keys = sorted(set().union(*[d.keys() for d in data.values()]), key=lambda k: int(k) if k.isdigit() else 0)
        for k in keys:
            label = next((d[k][1] for d in data.values() if k in d and len(d[k]) > 1), "")
            vals = [clean(data[l][k][2]) if k in data[l] and len(data[l][k]) > 2 else "" for l in LANGS]
            if keep(vals):
                rows.append([label or f"{rel[:-4]}.{k}"] + vals)
    return rows


def main(out, src):
    os.makedirs(out, exist_ok=True)
    total = 0
    en = os.path.join(src, "en")
    # script folders
    for d in sorted(x for x in os.listdir(en) if os.path.isdir(os.path.join(en, x))):
        files = sorted(os.path.relpath(p, en) for p in glob.glob(os.path.join(en, d, "**", "*.csv"), recursive=True))
        if d == "quest":
            groups = {}
            for f in files:
                groups.setdefault(f.split(os.sep)[1], []).append(f)
            for sub, fs in sorted(groups.items()):
                total += write(out, f"Quest_{sub}", script_files(src, fs))
        else:
            name = "".join(w.capitalize() for w in d.split("_"))  # cut_scene -> CutScene
            total += write(out, name, script_files(src, files))
    # root sheets
    for p in sorted(glob.glob(os.path.join(en, "*.csv"))):
        sheet = os.path.basename(p)[:-4]
        head, _ = load(p)
        if not head:
            continue
        names, types = head
        cols = [i for i, t in enumerate(types) if t == "str"]
        if not cols:
            continue
        data = {l: load(os.path.join(src, l, sheet + ".csv"))[1] for l in LANGS}
        rows = []
        for k in sorted(data["en"], key=lambda k: int(k) if k.lstrip("-").isdigit() else 0):
            for i in cols:
                vals = [clean(data[l][k][i]) if k in data[l] and len(data[l][k]) > i else "" for l in LANGS]
                if keep(vals):
                    col = names[i] or f"col{i}"
                    rows.append([f"{sheet}.{k}.{col}"] + vals)
        total += write(out, sheet, rows)
    print("total", total)


if __name__ == "__main__":
    main(*sys.argv[1:3])
