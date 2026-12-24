# GameCordance corpus

Aligned game text for the GameCordance wiki, in Japanese, English, French and German where the game has them.

## Layout

```
corpus/<Game>/qid_<File>.txt   message IDs
corpus/<Game>/ja_<File>.txt    Japanese
corpus/<Game>/en_<File>.txt    English
corpus/<Game>/fr_<File>.txt    French
corpus/<Game>/de_<File>.txt    German
```

A game has a file only for the languages it has; a missing language shows as an empty column. Line *n* of every file in a set is the same message. Message IDs are `<File>.<text id>`, using the game's own text IDs. Line breaks inside a message are written as a literal `\n`. Inline control tags such as `<?keyicon@31?>` or `<?itemName?>` are kept as they appear in the game files.

## Search

```
python3 search.py 黄金律
python3 search.py "Golden Order" --lang en
python3 search.py 律 --game EldenRing --file TalkMsg
python3 search.py 黄金律 --count
```

The pattern is a Python regular expression; `--lang` (ja, en, fr, de, qid) limits it to one column. Output is tab-separated: game, message ID, Japanese, English, French, German.

## Games

| Folder | Game | Source | Messages |
|---|---|---|---|
| `EldenRing` | Elden Ring, base game | [Carian Archive](https://github.com/AsteriskAmpersand/Carian-Archive) by AsteriskAmpersand (files without a suffix) | 45,089 in total |
| `EldenRing` | Elden Ring: Shadow of the Erdtree | [Impaler's Archive](https://github.com/ividyon/Impalers-Archive) by ividyon (files ending `_dlc01`, `_dlc02`) | (included above) |
| `DarkSouls1` | Dark Souls: Prepare to Die Edition, with Artorias of the Abyss (files ending `_Patch`) | "Dark Souls Text English/Japanese" sheet by u/kymojo, ripped with MeowMaritus' TextVessel (tab AllData_Unorganized) | 22,506 |
| `DarkSouls3` | Dark Souls III with Ashes of Ariandel (`_dlc1`) and The Ringed City (`_dlc2`) | [DarkSouls3.TextViewer](https://github.com/mrexodia/DarkSouls3.TextViewer) `ds3.json` by mrexodia (v1.1, 2017) | 24,310 |
| `FinalFantasyXIV` | Final Fantasy XIV (Global client 7.x) | [ffxiv-datamining-mixed](https://github.com/InfSein/ffxiv-datamining-mixed) by InfSein (SaintCoinach CSVs), commit of 3 Dec 2026 | 882,372 |
| `TearsOfTheKingdom` | The Legend of Zelda: Tears of the Kingdom (v1.2.1) | [TotkText](https://github.com/sh0wer1ee/TotkText) by sh0wer1ee (MSBT dump) | 47,018 |
| `WorldOfWarcraft` | World of Warcraft: Classic (1.12) and The Burning Crusade (files ending `_tbc`) | [pfQuest](https://github.com/shagu/pfQuest) by shagu (VMaNGOS and CMaNGOS databases, translations from MaNGOS Extras) | 84,204 |
| `TotalWarWarhammer`, `TotalWarWarhammer2`, `TotalWarWarhammer3` | Total War: Warhammer I, II, III (English only so far) | `vanilla_english.tsv` from the [Total War Translation Hub](https://github.com/Frodo45127/total_war_translation_hub) by Frodo45127 | 52,231; 120,683; 216,121 |
| `KingdomHearts2FinalMix` | Kingdom Hearts II Final Mix (PC, Steam release of HD 1.5+2.5 ReMIX; English, French and German so far) | Extracted from the user's own copy: message files cut from `kh2_first.pkg` and `kh2_fifth.pkg`, decrypted and decoded with code ported from [OpenKH](https://github.com/OpenKH/OpenKh) (`tools/kh2pc_to_corpus.py`) | 15,885 |
| `HarvestMoonFriendsOfMineralTown` | Harvest Moon: Friends of Mineral Town (GBA, 2003; Japanese, US English, German) | [fomt](https://github.com/mineraltown/fomt) by Wokann, StanHash and contributors (matching decompilation), commit of 16 Dec 2026 | 10,175 |
| `FieldsOfMistria` | Fields of Mistria (English 1.0.9, official French 1.0.2) | [FieldsOfMistria-Mods](https://github.com/AcTePuKc/FieldsOfMistria-Mods) by AcTePuKc (game strings in a Bulgarian translation project), commit of 18 Dec 2026 | 44,160 |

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

### Final Fantasy XIV notes

- Languages: Japanese, English, French, German. French and German start from Global client 7.41 in the source.
- Script files: `Quest_000` … (quest dialogue and journal, split by the game's numbered quest folders), `CutScene`, `Custom` (other scripted talk), `Dungeon`, `Raid`, `Opening` and the smaller folders. Message ID = the game's text label (`TEXT_CLSALC502_02065_SEQ_01`).
- Sheet files (`Item`, `Quest`, `Achievement`, `PlaceName`, `ENpcResident`, `BNpcName`, `Status`, `Action`, `DefaultTalk`, `Balloon`, `NpcYell` …): every text column; message ID = `<Sheet>.<row>.<column>`.
- Dropped: rows empty in every language, rows identical in all four languages (internal labels, paths, numbers), and `<SoftHyphen/>`. Other tags are kept: `<If(PlayerParameter(4))>…<Else/>…</If>` (gendered forms), `<Sheet(...)/>`, `<Emphasis>`, `<Split(...)/>`.
- A label can carry different text in different languages: the Japanese journal entry may be a recap where the English is a step summary (`TEXT_CLSALC502_02065_SEQ_01`).

### Tears of the Kingdom notes

- Languages: Japanese and English (American). No French or German in the source.
- One file set per message folder: `EventFlowMsg` (dialogue), `ActorMsg` (names and descriptions of items, characters, enemies), `LocationMsg`, `StaticMsg`, `LayoutMsg` (menus), `ChallengeMsg` (quests), `NpcTerrorMsg`, `ShoutMsg`, `StaffRollMsg`. Message ID = `<Folder>/<MSBT file>.<label>`.
- Furigana: `ja_` has the kanji only; `ruby_<Folder>.txt` has the same lines with the game's readings in brackets after the kanji (`話[はなし]`). Search doesn't read the ruby files.
- Colour, size and unknown control tags are dropped; page breaks are line breaks.

### World of Warcraft notes

- Languages: English, French, German. WoW has no official Japanese.
- **Not Blizzard's files.** pfQuest's data comes from emulator projects (VMaNGOS for Classic, CMaNGOS for TBC; French and German from MaNGOS Extras). Check a line against the game or Wowhead before citing it.
- `Quests` (message IDs `Quests.<id>.Title`, `.Objectives`, `.Description`), `Items`, `Units` (NPC and creature names), `Objects`, `Zones`.
- `_tbc` files hold only what The Burning Crusade adds or changes: entries in pfQuest's English TBC file, with the French and German TBC entries for the same IDs. French and German TBC entries with no English TBC entry are left out (they don't always match the English).
- Placeholders kept: `$N` player name, `$C` class, `$R` race, `$G male:female;`. `$B` is a line break.
- A French or German cell identical to the English is a shared proper name or untranslated text in the source (frequent in `Units` and `Objects`).

### Total War: Warhammer notes

- English only so far. French and German can be added from the game's own .loc files (RPFM export to TSV) with `tools/twloc_to_corpus.py --lang fr|de`; rows match by loc key. The games have no Japanese.
- Message ID = the loc key. Files are grouped by the key's first word (`Character`, `Diplomacy`, `Effects`, `Missions`, `Names`, `Advice` …); small groups are in `Other`.
- Warhammer III includes much of the text of I and II (Immortal Empires), so the same key can appear in more than one game folder.

### Kingdom Hearts II Final Mix notes

- Files are the game's message archives, one per world (`tt` Twilight Town, `hb` Hollow Bastion, `bb` Beast's Castle, `al` Agrabah, `ca` Port Royal, `dc` Disney Castle, `eh` The World That Never Was, `he` Olympus Coliseum, `lk` Pride Lands, `lm` Atlantica, `mu` Land of Dragons, `nm` Halloween Town, `po` 100 Acre Wood, `tr` Space Paranoids, `wi` Timeless River, `wm` world map, `di` Destiny Islands, `es` other), plus `jm` (Jiminy's Journal), `sys` (menus and system text), `gumi` (Gummi Ship) and `title_titl` (title screen). World files hold field dialogue and cutscene subtitles alike.
- Message IDs are the game's own text IDs; the English, French and German files share them (five `sys` messages exist in English only).
- The English font table writes the apostrophe as a separate glyph (decoded by OpenKH as ´); the corpus writes it as `'` so that searches for "don't" work.
- Icons are written `{icon N}`; colour, timing and position codes are dropped. `ₓ` is the game's multiplication sign. Rows empty or filled only with `ₓ` placeholders in every language are dropped.
- Japanese is not in this release's international files; it needs the Steam Japanese version.

## Keyness

The keyness figures on [GameCordance](https://gamecordance.miraheze.org/) and on the [keyness site](https://profpaq.github.io/GameCordance-corpus/) say how much more often a word appears in a game's text than in a reference text.

- **Score:** the number shown is the **Log Ratio** (Hardie 2014): the binary logarithm of the ratio between the word's relative frequency in the game and in the reference. 1 means twice as frequent, 2 four times, 10 about a thousand times. A word absent from the reference is counted as 0.5 occurrences there, so words found only in games get very high scores.
- **Key:** a word is *key* when its Log Ratio is at least 1, its log-likelihood (G², Rayson and Garside 2000) is at least 15.13 (p < 0.0001), and it occurs at least 2 times, said or written by at least 2 different speakers (each character counts as one speaker; the lore text and the poster and sign lettering count as one speaker each).
- **References:**
  - Word pages and franchise lists compare with general language: the BCCWJ short-unit frequency list (NINJAL, v1.0, doi:10.15084/00003218) for Japanese; the OpenSubtitles 2018 frequency lists of [Hermit Dave](https://github.com/hermitdave/FrequencyWords) (CC BY-SA 4.0) for English, French and German.
  - Installment lists compare a game with the other games of its franchise (for Pokémon, without HOME, Bank, Champions and the game's own remakes and sequels; see `tools/keyness/pokemon_reference.json`).
  - Term, text and dialogue lists compare the text's or character's lines with the rest of the same game.
- **Which text counts:** story and lore text (dialogue, voice lines, lore, Pokédex and item descriptions). Menus, settings, battle and system messages, stat text and voice lines about match mechanics (pings, items, shops, objectives) are left out. Story texts with no text in the game files are counted from fan transcriptions, named on the page (for Deadlock, the Deadlock Wiki's transcription of *The Binding of Oathkeeper*).
- **Spelling:** misspellings, dialect spellings, drawn-out words and run-together forms are counted under the standard spelling (*refridgertaor* → *refrigerator*, *lookin'* → *looking*, *helluva* → *hell of a*). Invented-language words are left as written.
- **Tokens:** Japanese is split with fugashi and UniDic (lemmas; katakana runs kept whole); English, French and German by letters. Word pages count every spelling the page lists, kanji and kana.
- **Lists on the wiki:** ranked by Log Ratio. The top list holds words only; proper names (including words formed from a place name, such as *Ixian*) are listed apart as a top 20. Interjections, leftover markup and word fragments are removed by hand; where a singular and its plural both qualify, the higher-scoring form is listed.

The tools are in `tools/keyness`; the result tables of the last run are on the `keyness-results` branch.

## Rights

The text belongs to its publishers (FromSoftware and Bandai Namco; Square Enix; Nintendo; Blizzard Entertainment; Sega, Creative Assembly and Games Workshop). It is collected here for research and citation. Credit for the extraction goes to the authors of the source dumps listed above.

### Harvest Moon: Friends of Mineral Town notes

- Languages: Japanese, English (US), German. The game has no French.
- The text is what the cartridges print, misspellings included ("prengant", "anythign"). The source's `texts.xlsx` has these corrected and is not used.
- Message ID = `<File>.<name>`. The names are the decompilation team's, not the game's. Scripts are grouped by event kind (`NPCEvent`, `LoveEvent`, `RivalEvent`, `FestivalEvent`, `TV` ...); `Item`, `ReferenceGuide` (library books) and `Interface` (shops, menus, town map, opening).
- 424 rows lack at least one language: the versions don't all have the same lines, and the source sometimes names a line differently per version.
- `{Press}` (wait for a button) is dropped. `{Player}`, `{NickName}`, `{Baby}` and `\xF0` to `\xFF` are fill-in slots.
- The game breaks lines at a fixed width, also inside a word, so a search can miss a word split over two lines.

### Fields of Mistria notes

- Languages: English and French. The game also has official Japanese, which the source does not include; it has no official German.
- French is the game's own beta translation from 1.0.2; 2,141 rows have none.
- Message ID = the game's localization key. `Bank` = the villagers' everyday lines, by character.
- Placeholders and tags are kept: `[Ari]` (the player), `[farm_name]`, `<she>...</she><he>...</he><they>...</they>`.
