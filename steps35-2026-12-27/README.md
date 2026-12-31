# Steps 3–5 on all of PokéCorpus: the results (2026-12-27)

Steps 3, 4 and 5 of the GameCordance method (`drafts/proposed-method.md` in the project), run on the tables of `build-2026-12-27/` (the second build of step 1) in Japanese, English, French and German. Scripts and rules: branch `pokecorpus-base`, folder `tools/pokecorpus_base/steps35/` (its `README.md`). Other franchises: branch `main`, `corpus/`, commit `fbc6c2a`. General corpus: branch `general-corpus`, thirteenth build (commit `b9fb778`).

Text is UTF-8, tab-separated, without quoting.

**These are the results of the thirteenth run (12-31)**, on the second build of step 1 and the thirteenth build of the general corpus (scripts: commit `3bf8054`). In the runs before it, some texts counted under the wrong move, item or kind of text:

- 558 copies of move descriptions stood under another move (HOME 404, *Battle Revolution* 88, Bank 59, others 7). A copy counted under the first line of its reprint group, and such a group is a chain of lines that resemble each other two by two. A copy now counts under the line it repeats.
- 286 copies in HOME of Pokédex entries about Mega, Primal and regional forms counted under the right Pokémon, but with the types of the ordinary form.
- Three move descriptions stood under Pound: Tera Blast (the second text in *Scarlet and Violet*), Nihil Light (*Legends: Z-A*) and Curse (the second text in *Champions*).
- 6,040 lines had the kind of a line they do not repeat, and some whole files had the wrong kind: the item descriptions of *Gold, Silver* and *Crystal* counted as move descriptions, about 1,950 move descriptions of HOME and Bank as item descriptions. In all, 21,641 lines changed kind.

The scripts now check this themselves (`check_species.py`, `check_subjects.py`): 43,588 Pokédex entries, 31,671 move descriptions and 25,907 item descriptions were compared with the games' own numbers, names and texts, and none stands under a wrong one; 3,483 entries and 4,621 item descriptions have nothing outside their own file to compare them with. Against the twelfth run, 27 to 34 of the types' words change per language (4.3), 81 to 102 of the key words per game (4.1), 79 to 144 of the words per kind of text (4.2), and 181 to 207 of the words of the other characteristics, most of them of the item categories.

This branch's history holds the twelfth run (commit `dc0c8eb`; it was the first with the Pokédex entries of *Scarlet and Violet*, *Black 2 and White 2* and *Pokopia* under the right Pokémon, and its types' words are to be preferred to those of earlier runs), the eleventh (commit `a21cfae`), the tenth (commit `bb9beb3`), the ninth (commit `0ccb875`), the eighth (commit `8a0b59c`), the seventh (commit `4290807`), the sixth (commit `dc77e39`), the fifth (commit `d412ddf`) and the fourth (commit `0e700a8`). The three runs on the first build are on branch `pokecorpus-base-data`, folder `steps35-2026-12-26/`. In them many rare words were spellings or forms of a common word, cries, or lines in another language.

| File | What it holds |
|---|---|
| `counted_<lang>.tsv.gz` | every message counted in the language (story and lore, and move descriptions): `uid`, `game`, `kind`, `user` (evolution line, move, item, reprint group or text unit), `subject`, `types`, `newly_written` (0 for a reprint, counted once in the game that first wrote it) |
| `other_franchises_counts.tsv.gz` | the other franchises' words: `language`, `franchise`, `word`, `count` |
| `other_franchises_files.tsv` | the other franchises' files read, the rule applied (`all`, `sent` = sentences only, `caption`), and the texts each added |
| `general_rates_<lang>.tsv.gz` | (added 12-27) the general corpus's rates of English, French and German words, filed under the base's dictionary forms: the reference of K1 |
| `step3_<lang>.tsv.gz` | every word that is not set aside and not a name: `count`, `users`, general rate, everyday level, K1 (result, G², Log Ratio), the other franchises' count, K2, L3, L4, `pile`, `nominated`, `shared_by_all_games`, `L3_used_less_in`, `L3_used_more_in`, `L3_steady` |
| `step41_<lang>.tsv.gz` | the words key in one game (K3): game, word, counts, users, G², Log Ratio |
| `step42_<lang>.tsv.gz` | per kind of text, the words key in K4 or locked in L2, and the style words |
| `step43_<lang>.tsv` | the types' words: kind, type, word, units of the type, log₂ of the rate ratio, chance, count, L1 label, everyday level |
| `step44_<lang>.tsv.gz` | per member (evolution line, move): its key words (jargon or voice) and the type's words it avoids |
| `words_<lang>.tsv.gz` | per Japanese content word and translation: units, status (mirrored, split, no mirror, cannot tell), full and partial members, the shares of its uses under each label |
| `mirrors_<lang>.tsv.gz` | every candidate pair: units linked, forward, back, route (seen often, confirmed), member (full, partial) |
| `places_<lang>.tsv.gz` | every labelled use: message, position, language of the word, word, label (mirrored, lumped, other rendering, dropped, added), the words it is linked to. All labels unchecked |
| `rescued.tsv.gz` | every mirror group that passes (step 5.3), once per level, context (game, kind or type), language and count (full, or full and partial): the Japanese words of the group, the words counted, uses, result, the words that pass alone, the rare words, and the make-up (every word fell short / words that fell short and words that failed / a word of the group passes alone) |
| `rare_words_<lang>.tsv.gz` | one row per rare word, whether or not a group of it passed: rare in the franchise (1) or only in some games, kinds or types; its uses, messages, units, games and kinds; where all its uses are (one unit, one installment, one kind of text, several); the games with its reprints; general rate, everyday level, uses in the other franchises; the levels where a mirror group of it passed; its common group-mates with their counts; its message IDs |
| `fell_short_<lang>.tsv.gz` | one row per word, level and context where it fell short: the run, its uses, units and message IDs there, how many mirror groups passed, which subject groups passed, its common group-mates there |
| `subjects.tsv` | every subject group that passes (step 5.4) |
| `groupings43_<lang>.tsv` | the words of the groups of the other characteristics (item category, item pocket, damage class, colour, shape, habitat, egg group, gender): characteristic, group, word, units of the group, log₂ of the rate ratio, chance, count, L1 label, everyday level |
| `groupings44_<lang>.tsv.gz` | per member of those groups: its key words and the group's words it avoids |
| `groupings_rescued.tsv.gz`, `groupings_subjects.tsv`, `groupings_fell_short_<lang>.tsv.gz` | the mirror groups and subject groups that pass, and the words that fell short, for those groups |
| `groupings.json` | their summary |
| `pokedex_tags.tsv.gz` | (12-28) every Pokédex entry with its tags, each in columns of its own: types, egg groups (and where they come from), gender |
| `type_words_<lang>`, `egg_group_words_<lang>`, `gender_words_<lang>` (`.tsv` or `.tsv.gz`) | (12-28) the key words of each tag, with the IDs of the entries they rest on. A list is counted by its own tag only; `also_key_for_…` is for comparison |
| `steps34.json`, `step51-52.json`, `step53-54.json` | the summaries |
| `check35.json`, `check_rare.json` | the checks (`check35.py`, `check_rare.py`) |
| `trial_stages/` | (12-30) the method on the Pokédex entries of evolution lines with one, two and three stages (`trial_stages.py` and its two companions): `groupings43_<lang>.tsv` the key words, `variants/` other ways of counting stages, `single/` one Pokémon per line, `checks.json` (luck, amount of text, other characteristics), `tendencies.tsv`, `meanings.tsv`, `evolving.tsv` |
| `trial_mineral/`, `trial_mineral_nopsychic/` | (12-30) the key words of the genderless Pokémon of the Mineral Egg Group (`trial_mineral.py`), and the same without Psychic-type Pokémon |
| `SHA256SUMS` | checksums |

A word written with its part of speech (*mine/noun*, *like/verb*) is the ordinary word where the spelling is also a function word; the plain form is the function word.
