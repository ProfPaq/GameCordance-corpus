# GameCordance corpus

Aligned Japanese–English game text for the GameCordance wiki.

## Layout

```
corpus/<Game>/qid_<File>.txt   message IDs
corpus/<Game>/ja_<File>.txt    Japanese
corpus/<Game>/en_<File>.txt    English
```

Line *n* of the three files in a set is the same message. Message IDs are `<File>.<text id>`, using the game's own text IDs. Line breaks inside a message are written as a literal `\n`. Inline control tags such as `<?keyicon@31?>` or `<?itemName?>` are kept as they appear in the game files.

## Search

```
python3 search.py 黄金律
python3 search.py "Golden Order" --lang en
python3 search.py 律 --game EldenRing --file TalkMsg
python3 search.py 黄金律 --count
```

The pattern is a Python regular expression. Output is tab-separated: game, message ID, Japanese, English.

## Games

| Folder | Game | Source | Messages |
|---|---|---|---|
| `EldenRing` | Elden Ring, base game | [Carian Archive](https://github.com/AsteriskAmpersand/Carian-Archive) by AsteriskAmpersand (files without a suffix) | 45,089 in total |
| `EldenRing` | Elden Ring: Shadow of the Erdtree | [Impaler's Archive](https://github.com/ividyon/Impalers-Archive) by ividyon (files ending `_dlc01`, `_dlc02`) | (included above) |
| `DarkSouls1` | Dark Souls: Prepare to Die Edition, with Artorias of the Abyss (files ending `_Patch`) | "Dark Souls Text English/Japanese" sheet by u/kymojo, ripped with MeowMaritus' TextVessel (tab AllData_Unorganized) | 22,506 |

### Dark Souls 1 notes

- PC release (Prepare to Die Edition), not Remastered. `_Patch` files hold the text the DLC patch added or changed.
- `WeaponNames` lists every upgrade level ("Dagger+1", "Dagger+2" …), as the game files do.
- Dropped: rows that are `<null>` or `<empty>` in both languages, and the sheet's machine-translation column.

### Elden Ring notes

- Both sources are FMG message files unpacked with UXM and converted with Yabber/WitchyBND. Neither states the game patch. Carian Archive predates the DLC, so base-game text may differ from the current patch where FromSoftware revised it.
- `_dlc01` and `_dlc02` files hold only text added by Shadow of the Erdtree; base-game text is in the files without a suffix.
- Dropped: rows that are empty or `%null%` in both languages, FromSoftware's placeholder rows (`DLC dummy`, `(dummyText)`), and the terms of service (`ToS_win64`).
- File names follow the game: `TalkMsg` dialogue, `*Name` / `*Info` / `*Caption` item names, short and long descriptions, `PlaceName`, `NpcName`, `EventTextFor*` prompts, `BloodMsg` message templates, `GR_*` menus and system text, `LoadingText` loading tips.

## Rights

The text belongs to FromSoftware and Bandai Namco. It is collected here for research and citation. Credit for the extraction goes to the authors of the source dumps listed above.
