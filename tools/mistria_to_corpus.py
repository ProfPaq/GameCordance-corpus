#!/usr/bin/env python3
"""Fields of Mistria -> corpus files (English, French).

Usage: python3 tools/mistria_to_corpus.py OUT_DIR MODS_CHECKOUT

Source: AcTePuKc/FieldsOfMistria-Mods (a Bulgarian translation project).
English = its source catalogue of the game's English strings
(package/localization/source_caches/bul.meta.toml, game 1.0.9).
French = the "french" column of translation/review/*.tsv, which its
export_bulgarian_comparison.py copies from the game's own translations/fra
file (game 1.0.2). The Russian and Bulgarian columns are not read.

Message ID = the game's own localization key. Files follow the key's first word;
Conversations are split, with the villagers' everyday lines in Bank.
French is left empty where the source has none, where the English changed
between 1.0.2 and 1.0.9, and where a line of over 30 characters is identical to
the English. Keys no longer in the 1.0.9 English are dropped.
"""
import csv, glob, os, sys, tomllib

NAMES = {"Conversations": "Conversations", "Cutscenes": "Cutscenes", "items": "Items", "quests": "Quests",
         "letters": "Letters", "ui": "Ui", "perks": "Perks", "ranching": "Ranching", "museum_wings": "Museum",
         "player_assets": "PlayerAssets", "npcs": "Npcs", "locations": "Locations"}


def norm(s):
    return s.replace("\r", "").replace("\\n", "\n").strip()


def main(out, repo):
    p = os.path.join(repo, "mods/bulgarian-localization/package/localization/source_caches/bul.meta.toml")
    en = tomllib.load(open(p, "rb"))["asset_properties"]
    tsv = {}
    for f in sorted(glob.glob(os.path.join(repo, "translation/review/*.tsv"))):
        for r in csv.DictReader(open(f, encoding="utf-8-sig", newline=""), delimiter="\t"):
            tsv[r["key"]] = r
    files, stat = {}, dict(changed=0, same=0, none=0)
    for k in sorted(en):
        e = norm(en[k])
        if not any(c.isalpha() for c in e): continue
        r = tsv.get(k); f = norm(r["french"]) if r else ""
        if not f: stat["none"] += 1
        elif norm(r["english"]) != e: stat["changed"] += 1; f = ""
        elif f == e and len(e) > 30: stat["same"] += 1; f = ""
        g = "Bank" if k.startswith("Conversations/Bank/") else NAMES.get(k.split("/")[0], "Misc")
        files.setdefault(g, []).append((k, e, f))
    os.makedirs(out, exist_ok=True)
    for g, rows in files.items():
        for i, pre in enumerate(("qid", "en", "fr")):
            with open(os.path.join(out, f"{pre}_{g}.txt"), "w", encoding="utf-8") as fh:
                fh.write("".join(r[i].replace("\t", " ").replace("\n", "\\n") + "\n" for r in rows))
        print(g, len(rows), sum(1 for r in rows if r[2]))
    print("total", sum(map(len, files.values())), "French", sum(1 for v in files.values() for r in v if r[2]), "French left empty:", stat)


if __name__ == "__main__":
    main(*sys.argv[1:3])
