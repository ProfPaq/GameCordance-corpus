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

| `DarkSouls3` | Dark Souls III with Ashes of Ariandel (`_dlc1`) and The Ringed City (`_dlc2`) | [DarkSouls3.TextViewer](https://github.com/mrexodia/DarkSouls3.TextViewer) `ds3.json` by mrexodia (v1.1, 2017) | 24,310 |

### Dark Souls III notes

- **Dialogue is stored in blocks.** The source keeps each conversation as one block, so a `Conversations` line is a whole conversation, with the spoken lines separated by `\n`. Japanese and English blocks share IDs, but their lines don't always pair one to one; the Japanese has more lines in total.
- Item files are named `<Kind>Name`, `<Kind>Summary` (in-game short description) and `<Kind>Description` (long description), for Weapon, Armor, Ring, Item and Spell. Weapons and armour have almost no short descriptions in the game.
- The other files keep the game's own per-message IDs: `PlaceName`, `NPCName`, `EventText`, `MovieSubtitles`, `BloodCharacter` (message templates), menus (`MenuCommonText`, `MenuOther`, `FDP*`) and help text.
- Dropped: rows empty in both languages, the banned-word list for player messages (`FDP_NGWord`), and the PS4 and Xbox One copies of the system messages.
- The data dates from 2017 (both DLCs included); text revised in later patches may be in its older form.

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
