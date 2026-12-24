# General corpus (trial)

Scripts that build a general-language corpus for Japanese, English, French and German, as the reference for keyness against general language. Trial build of 24 December 2026; nothing on the wiki rests on it yet. The scripts are kept as they were run: paths point to the workspace they ran in (`/home/claude/gen/`) and need changing before a run elsewhere. No corpus data is in this repository.

## What a build does

Four sources per language (encyclopedia, news, books, web), 20 million words each, seed 1223.

1. Take out repeated lines, templated lines and lines in another language (`boiler.py`).
2. News: at most 500 documents per site; no sites from another of the languages' countries.
3. Put every word under its dictionary form with the code the game-text tools use: Japanese as `tools/keyness/freq.py` (katakana runs joined, numbers left out); English, French and German with `tools/keyness/forms.py`. That module needs, per language, how often each word form is used and how often it is capitalised; `stats_efd.py` counts this over the four sources before the build.
3b. Count words per source in 20 chunks of about 1 million words and 200 of about 100,000, with neighbour pairs and example sentences (`build_ja.py`, `build_efd.py`).
4. Write the tables (`tables.py`): general rate (highest and lowest source dropped), everyday level (core, common, neither, cannot tell), neighbour flag, and for Japanese the reading flag.
5. Count every flagged pair as one word and build again; repeat until few words are flagged. A joined word found in one source only is deleted.

`pos_efd.py` makes the function-word lists for English, French and German. `fur.py` compares the tokenizer's Japanese readings with a furigana corpus. `tables.py` also reads the word tables of an earlier build, for the Japanese subtitles column and for comparison.

Order of a full rebuild: build with empty pair lists → tables (gives the pairs) → build again with the pairs → tables.

## Sources (downloaded when building, not kept here)

| Source | Japanese | English, French, German |
|---|---|---|
| Encyclopedia | `wikimedia/wikipedia` 20231101.ja, file 14 | `wikimedia/wikipedia` 20231101, last file of each language |
| News | `hotchpotch/multilingual_cc_news`, `ja`, nine files | `hotchpotch/multilingual_cc_news` (en, de), file 0; `CloverSearch/cc-news-mutlilingual` 2016/fr |
| Books | Aozora Bunko, `globis-university/aozorabunko-clean`, modern spelling | Project Gutenberg, `manu/project_gutenberg`, file 0 of each language |
| Web | CC-100, `range3/cc100-ja`, train_13 | OSCAR sample, `nthngdy/oscar-small` |
| Readings | NDL Lab furigana corpus of Aozora Bunko, copy `Calvin-Xu/Furigana-Aozora` | |

All from Hugging Face. Needs: pyarrow, fugashi, unidic-lite, simplemma, spacy with the small English, French and German models.
