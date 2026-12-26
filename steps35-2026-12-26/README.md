# Steps 3–5 on all of PokéCorpus: the results (2026-12-26)

Steps 3, 4 and 5 of the GameCordance method (`drafts/proposed-method.md` in the project), run on the tables of `build-2026-12-26/` in Japanese, English, French and German. Scripts and rules: branch `pokecorpus-base`, folder `tools/pokecorpus_base/steps35/` (its `README.md`). Other franchises: branch `main`, `corpus/`, commit `fbc6c2a`. General corpus: branch `general-corpus`, tenth build (commit `8fbabab`).

Text is UTF-8, tab-separated, without quoting.

| File | What it holds |
|---|---|
| `counted_<lang>.tsv.gz` | every message counted in the language (story and lore, and move descriptions): `uid`, `game`, `kind`, `user` (evolution line, move, item, reprint group or text unit), `subject`, `types`, `newly_written` (0 for a reprint, counted once in the game that first wrote it) |
| `other_franchises_counts.tsv.gz` | the other franchises' words: `language`, `franchise`, `word`, `count` |
| `other_franchises_files.tsv` | the other franchises' files read, the rule applied (`all`, `sent` = sentences only, `caption`), and the texts each added |
| `step3_<lang>.tsv.gz` | every word that is not set aside and not a name: `count`, `users`, general rate, everyday level, K1 (result, G², Log Ratio), the other franchises' count, K2, L3, L4, `pile`, `nominated`, `shared_by_all_games` |
| `step41_<lang>.tsv.gz` | the words key in one game (K3): game, word, counts, users, G², Log Ratio |
| `step42_<lang>.tsv.gz` | per kind of text, the words key in K4 or locked in L2, and the style words |
| `step43_<lang>.tsv` | the types' words: kind, type, word, units of the type, log₂ of the rate ratio, chance, count, L1 label, everyday level |
| `step44_<lang>.tsv.gz` | per member (evolution line, move): its key words (jargon or voice) and the type's words it avoids |
| `words_<lang>.tsv.gz` | per Japanese content word and translation: units, status (mirrored, split, no mirror, cannot tell), full and partial members, the shares of its uses under each label |
| `mirrors_<lang>.tsv.gz` | every candidate pair: units linked, forward, back, route (seen often, confirmed), member (full, partial) |
| `places_<lang>.tsv.gz` | every labelled use: message, position, language of the word, word, label (mirrored, lumped, other rendering, dropped, added), the words it is linked to. All labels unchecked |
| `rescued.tsv.gz` | every group rescued (step 5.3): level, context (game, kind or type), language, count (full, or full and partial), the Japanese words of the group, the words counted, uses, result, and its make-up: every word fell short / words that fell short and words that failed / a word of the group passes alone |
| `subjects.tsv` | every subject group that passes (step 5.4) |
| `groupings43_<lang>.tsv` | (added 12-26) the words of the groups of the other characteristics (item category, item pocket, damage class, colour, shape, habitat): characteristic, group, word, units of the group, log₂ of the rate ratio, chance, count, L1 label, everyday level |
| `groupings44_<lang>.tsv.gz` | (added 12-26) per member of those groups: its key words and the group's words it avoids |
| `groupings_rescued.tsv.gz`, `groupings_subjects.tsv` | (added 12-26) the mirror groups rescued and the subject groups that pass, for those groups |
| `groupings.json` | (added 12-26) their summary |
| `steps34.json`, `step51-52.json`, `step53-54.json` | the summaries |
| `check35.json` | the checks (`check35.py`) |
| `SHA256SUMS` | checksums |
