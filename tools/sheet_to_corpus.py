"""Convert a long-format text sheet (CSV with Language, Type, ID, Value columns)
into line-aligned corpus files, one set per Type.

Usage: python3 sheet_to_corpus.py OUT_DIR CSV_FILE

Made for u/kymojo's "Dark Souls Text English/Japanese" sheet (tab
AllData_Unorganized). Values already carry line breaks as a literal \\n.
Rows that are <null>/<empty> in both languages are dropped.
"""
import collections
import csv
import os
import sys

LANGS = {"English": "en", "Japanese": "ja"}
NULLS = {"", "<null>", "<empty>"}


def main():
    out_dir, csv_file = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    data = collections.defaultdict(lambda: collections.defaultdict(dict))
    with open(csv_file, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            lang = LANGS.get(r["Language"])
            if lang:
                data[r["Type"]][int(r["ID"])][lang] = r["Value"].replace("\r", "").replace("\n", "\\n")
    total = 0
    for typ in sorted(data):
        rows = []
        for i in sorted(data[typ]):
            e, j = data[typ][i].get("en", ""), data[typ][i].get("ja", "")
            if e.strip() in NULLS and j.strip() in NULLS:
                continue
            rows.append((f"{typ}.{i}", e, j))
        if not rows:
            continue
        for lang, col in (("qid", 0), ("en", 1), ("ja", 2)):
            with open(os.path.join(out_dir, f"{lang}_{typ}.txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(r[col] for r in rows) + "\n")
        total += len(rows)
        print(f"{typ}\t{len(rows)}")
    print(f"TOTAL\t{total}")


if __name__ == "__main__":
    main()
