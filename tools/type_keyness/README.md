# Type keyness builders (working copy, 2026-12-24)

Scripts and maps behind the type keyness lists (GameCordance type pages), copied as they stand in the working directory `/home/claude/types`. Committed so that the general corpus (`tools/general_corpus/`, branch `general-corpus`) and the type lists can share one piece of code for dictionary forms. The scripts still use the absolute paths of that working directory (`/home/claude/types`, `/home/claude/pc_clean`, `/home/claude/pokeapi`); they are not yet runnable from the repository. Large intermediate files (token caches, alignments, pickles) are left out.

## Order of the pipeline (`run_terms.sh`)

1. `build.py` — Pokédex entries and move descriptions per type from PokéCorpus (`load.py`).
2. `rebuild5.py <lang>` — tokens, joins and counts; keyness per type (Mantel–Haenszel rate ratio over ten bands, exact luck check). Execs the head of `shuffle_test.py`. Japanese tokens via `tools/keyness/freq.py`; English, French, German via `lemmatize_freq.py` (simplemma) and `defix.py` (German capitalised nouns). `FIX5` inside `rebuild5.py` holds the line-independent root and abbreviation fixes; `prenorm()` the hyphen rules.
3. `joinnames.py` — joins PokeAPI names, type compounds and the 11 game terms (`GAME_TERMS`) in all four languages.
4. `align_prep.py`, `ko_prep.py`, `align_run.py` (eflomal), `pairtab.py`, `line_extra.py` — word alignment ja–en/fr/de/ko and the Korean/Chinese lines.
5. Kana fix: `reprint_kanji.py` (kanji reprints, `maps/kanji_for_kana.json`), `kana_relabel.py` (votes from translations, Korean, Chinese, Japanese context → `maps/kana_map.json`), `kana_hand.py` (hand rules, appended to the map), `kana_check13.py` (fixes from the check of 12-22, map changed in place). `kana_fix5.py` and `maps/kana_fix.json` are the earlier kana substitution step.
6. `compound_join.py` — kanji compounds counted whole when JMdict has them (`maps/compound_map.json`); split readings under both words (`maps/both_map.json`). Applied in `rebuild5.py` after the kana map.
7. `final_lists6.py`, `gloss_new6.py`, `make_pages6.py` — lists, glosses and the Keyness sections. `funcwords.py` is the function-word filter.

Rules and decisions: `rules/rulebook.md` 5.9a in the project; details: `logs/type-keyness.md`.

## Shared dictionary forms (2026-12-24)

`rebuild5.py` now takes English, French and German dictionary forms from `tools/keyness/forms.py` (taken from the branch `general-corpus`, commit 86e46ae) in place of `lemmatize_freq.lem` and `defix.de_lem`. Passed in: PokeAPI species names as names; `leaves -> leaf`, `minigears -> minigear` (English); the `defix.POST` entries the module does not hold, and `klauen -> klaue` when mostly capitalised (German). `FIX5` is still applied after the module. `ING=0` switches off the module's English -e rule.

Result (type lists, all 18 types, four languages): with the English rule off, no word enters or leaves any list. With it on, English only: Poison Pokédex second list loses *dilute*; Rock Pokédex second list loses *clothe*; Dragon Pokédex second list gains *wing*; Psychic moves: *status condition* moves from the second list to the main list and *barrier* the other way. The rule also leaves *opposing* (517 uses), *devastating*, *irritating*, *diluting* as -ing words, and turns *pores* into *por* and *waning* into *wan*.
