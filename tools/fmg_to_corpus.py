"""Convert Yabber/WitchyBND FMG XML (engUS + jpnJP) into line-aligned corpus files.

Usage: python3 fmg_to_corpus.py OUT_DIR EN_DIR JA_DIR [EN_DIR JA_DIR ...]

For each FMG file name present in an EN_DIR, writes OUT_DIR/en_<name>.txt,
ja_<name>.txt and qid_<name>.txt. Line n of each file is the same message.
Newlines inside a message are written as a literal backslash-n.
Entries that are empty or %null% in every language are dropped.
"""
import os
import sys
import xml.etree.ElementTree as ET

SKIP = {"ToS_win64"}  # terms of service, not game text
NULLS = {"", "%null%"}
DUMMIES = {"DLC dummy", "(dummyText)"}  # FromSoftware placeholder rows


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig") as f:
        root = ET.fromstring(f.read())
    out = {}
    for t in root.iter("text"):
        out[int(t.get("id"))] = t.text or ""
    return out


def clean(s):
    return s.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")


def main():
    out_dir = sys.argv[1]
    pairs = sys.argv[2:]
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for en_dir, ja_dir in zip(pairs[0::2], pairs[1::2]):
        for fn in sorted(os.listdir(en_dir)):
            if not fn.endswith(".fmg.xml"):
                continue
            name = fn[: -len(".fmg.xml")]
            if name in SKIP:
                continue
            en = load(os.path.join(en_dir, fn))
            ja = load(os.path.join(ja_dir, fn))
            rows = []
            for i in sorted(set(en) | set(ja)):
                e, j = en.get(i, ""), ja.get(i, "")
                if e.strip() in NULLS and j.strip() in NULLS:
                    continue
                if e.strip() in DUMMIES:
                    continue
                rows.append((f"{name}.{i}", clean(e), clean(j)))
            if not rows:
                continue
            for lang, col in (("qid", 0), ("en", 1), ("ja", 2)):
                with open(os.path.join(out_dir, f"{lang}_{name}.txt"), "w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(r[col] for r in rows) + "\n")
            total += len(rows)
            print(f"{name}\t{len(rows)}")
    print(f"TOTAL\t{total}")


if __name__ == "__main__":
    main()
