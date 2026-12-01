"""Convert mrexodia's DarkSouls3.TextViewer ds3.json into line-aligned corpus files.

Usage: python3 ds3json_to_corpus.py OUT_DIR ds3.json

- Item categories (weapon, armor, accessory, item, magic) become
  <Cat>Name / <Cat>Summary (in-game short description) / <Cat>Description
  (the long "knowledge" text), split into _dlc1 / _dlc2 files by the dlc flag.
- conversations become Conversations[_dlcN]. The viewer stores each
  conversation as one block, so one corpus line = one block, not one spoken line.
- containers (the remaining FMG files) keep their own per-message IDs. Skipped:
  FDP_NGWord (banned-word list) and the PS4/Xbox One system-message duplicates.
"""
import json
import os
import re
import sys

ITEM_CATS = {"weapon": "Weapon", "armor": "Armor", "accessory": "Ring", "item": "Item", "magic": "Spell"}
ITEM_FIELDS = {"name": "Name", "description": "Summary", "knowledge": "Description"}
SKIP_CONTAINERS = re.compile(r"^(FDP_NGWord|FDP_system message_(ps4|xboxone))")
NULLS = {"", "%null%", "<null>"}


def clean(s):
    return (s or "").replace("\r\n", "\n").replace("\r", "\n").replace("\n", "\\n")


def file_name(container):
    base, _, dlc = container.partition("_dlc")
    words = re.split(r"[ _]+", base)
    name = "".join(w[:1].upper() + w[1:] for w in words if w)
    return name + (f"_dlc{dlc}" if dlc else "")


def main():
    out_dir, src = sys.argv[1], sys.argv[2]
    langs = json.load(open(src, encoding="utf-8-sig"))["languages"]
    en, ja = langs["engUS"], langs["jpnJP"]
    files = {}  # name -> {id: (en, ja)}

    def put(name, i, e, j):
        files.setdefault(name, {})[i] = (clean(e), clean(j))

    for cat, label in ITEM_CATS.items():
        for k in set(en[cat]) | set(ja[cat]):
            e, j = en[cat].get(k, {}), ja[cat].get(k, {})
            dlc = (e or j).get("dlc") or 0
            suffix = f"_dlc{dlc}" if dlc else ""
            for field, flabel in ITEM_FIELDS.items():
                put(f"{label}{flabel}{suffix}", int(k), e.get(field), j.get(field))

    for k in set(en["conversations"]) | set(ja["conversations"]):
        e, j = en["conversations"].get(k, {}), ja["conversations"].get(k, {})
        dlc = (e or j).get("dlc") or 0
        put("Conversations" + (f"_dlc{dlc}" if dlc else ""), int(k), e.get("text"), j.get("text"))

    ec = {v["name"]: v["content"] for v in en["containers"].values()}
    jc = {v["name"]: v["content"] for v in ja["containers"].values()}
    for cname in set(ec) | set(jc):
        if SKIP_CONTAINERS.match(cname):
            continue
        e, j = ec.get(cname, {}), jc.get(cname, {})
        for k in set(e) | set(j):
            put(file_name(cname), int(k), e.get(k), j.get(k))

    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for name in sorted(files):
        rows = [(f"{name}.{i}", e, j) for i, (e, j) in sorted(files[name].items())
                if not (e.strip() in NULLS and j.strip() in NULLS)]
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
