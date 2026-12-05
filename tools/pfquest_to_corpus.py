#!/usr/bin/env python3
"""World of Warcraft (Classic 1.12 and The Burning Crusade 2.4.3): pfQuest database -> corpus files.

Usage: python3 tools/pfquest_to_corpus.py OUT_DIR PFQUEST_DIR

Source: shagu/pfQuest, db/<locale>/{quests,items,units,objects,zones}[-tbc].lua.
pfQuest's Classic data comes from the VMaNGOS world database, its TBC data from
CMaNGOS, with translations from MaNGOS Extras. These are emulator databases, not
Blizzard's files: check a line against the game or Wowhead before citing it.

Languages: en (enUS), fr (frFR), de (deDE). No Japanese exists for WoW.

Corpus files:
  Quests   message IDs Quests.<quest id>.Title / .Objectives / .Description
  Items, Units (NPC and creature names), Objects, Zones   <File>.<id>
Files ending _tbc hold only what TBC adds or changes compared with Classic: the
entries in pfQuest's English TBC file, with the French and German TBC entries for
the same IDs (blank where those files have none). French and German TBC entries
without an English TBC entry are left out: they don't always match the English
(quest 7 has a later French text with different numbers).
Kept as in the source: $N / $n (player name), $C (class), $R (race), $G male:female;
markers, and $B (line break, also written as \\n here).
"""
import os, re, sys

LOCS = {"en": "enUS", "fr": "frFR", "de": "deDE"}
STR = r'"((?:[^"\\]|\\.)*)"'
FIELDS = {"T": "Title", "O": "Objectives", "D": "Description"}


def unescape(s):
    s = re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s)
    return s.replace("\r", "").replace("\n", "\\n").replace("$B", "\\n").replace("$b", "\\n")


def parse(path, kind):
    if not os.path.exists(path):
        return {}
    text = open(path, encoding="utf-8").read()
    out = {}
    if kind == "quests":
        for m in re.finditer(r"^  \[(\d+)\] = \{\n(.*?)^  \},", text, re.M | re.S):
            for f, v in re.findall(r'\["([TOD])"\] = ' + STR, m.group(2)):
                out[(int(m.group(1)), FIELDS[f])] = unescape(v)
    else:
        for i, v in re.findall(r"^  \[(\d+)\] = " + STR, text, re.M):
            out[(int(i), None)] = unescape(v)
    return out


def write(out, name, rows):
    if not rows:
        return 0
    for i, pre in enumerate(["qid", "en", "fr", "de"]):
        with open(os.path.join(out, f"{pre}_{name}.txt"), "w", encoding="utf-8") as fh:
            fh.write("".join(r[i] + "\n" for r in rows))
    return len(rows)


def main(out, src):
    os.makedirs(out, exist_ok=True)
    total = 0
    order = {"Title": 0, "Objectives": 1, "Description": 2, None: 0}
    for kind in ["quests", "items", "units", "objects", "zones"]:
        name = kind.capitalize()
        classic = {l: parse(os.path.join(src, "db", loc, f"{kind}.lua"), kind) for l, loc in LOCS.items()}
        tbc_raw = {l: parse(os.path.join(src, "db", loc, f"{kind}-tbc.lua"), kind) for l, loc in LOCS.items()}
        keys = sorted(set().union(*classic.values()), key=lambda k: (k[0], order[k[1]]))
        rows = []
        for k in keys:
            vals = [classic[l].get(k, "") for l in LOCS]
            if any(vals):
                rows.append([f"{name}.{k[0]}" + (f".{k[1]}" if k[1] else "")] + vals)
        total += write(out, name, rows)
        tkeys = sorted(tbc_raw["en"], key=lambda k: (k[0], order[k[1]]))
        rows = []
        for k in tkeys:
            vals = [tbc_raw[l].get(k, "") for l in LOCS]
            old = [classic[l].get(k, "") for l in LOCS]
            if any(vals) and vals != old:
                rows.append([f"{name}.{k[0]}" + (f".{k[1]}" if k[1] else "")] + vals)
        total += write(out, name + "_tbc", rows)
    print("total", total)


if __name__ == "__main__":
    main(*sys.argv[1:3])
