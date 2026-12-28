# General corpus (trial)

Scripts that build a general-language corpus for Japanese, English, French and German, as the reference for keyness against general language. Trial build of 28 December 2026 (the thirteenth); nothing on the wiki rests on it yet. The scripts are kept as they were run: paths point to the workspace they ran in (`/home/claude/gen/`) and need changing before a run elsewhere. No corpus text is in this repository, apart from the example sentences in `general_corpus/`.

## What a build does

Four sources per language (encyclopedia, news, books, web), 20 million words each, seed 1223.

1. **Clean** (`clean_efd.py`; for Japanese inside `build_ja.py`): repeated lines, templated lines and lines in another language out (`boiler.py`); news at most 500 documents per site, no sites from another of the languages' countries. The cleaned text is stored once, outside the repository.
2. **Count** (`build_efd.py`, `build_ja.py`): invisible hyphens and zero-width characters taken out of the words (94,000 places, mostly in German and French news and web text), then every sentence through the reader the game text can use too: `tools/keyness/sentence_forms.py` for English, French and German, `tools/keyness/freq.py` for Japanese. Flagged pairs count as one word. In one pass: uses in 20 chunks of about 1 million words and 200 of about 100,000, neighbour pairs, example sentences, uses of every word form.
3. **Tables** (`tables.py`): general rate (highest and lowest source dropped), everyday level (core, common, neither, cannot tell), function-word mark (`tools/keyness/function_words.tsv`), neighbour flag, and for Japanese the reading flag. A joined word found in one source only is deleted.
4. Count every flagged pair as one word and build again; repeat until few words are flagged. The thirteenth build uses the pairs of the first three rounds; no round was run after the dictionary forms changed (186 English, 116 French, 181 German words are flagged). Pairs whose words the neighbour rules file in two ways are given one name (`SAME` in `build_efd.py`, found by `checks/pairshift.py`).

`word_form_tables/` holds the scripts and hand-read lists behind the shared tables of dictionary forms and function words. `checks/` holds the scripts used to test and read the build. `stats_efd.py` counts how often each word form is used and capitalised, for the tables. `pos_efd.py` made the first function-word lists, by a tagger. `fur.py` compares the tokenizer's Japanese readings with a furigana corpus.

## Sources (downloaded when building, not kept here)

| Source | Japanese | English, French, German |
|---|---|---|
| Encyclopedia | `wikimedia/wikipedia` 20231101.ja, file 14 | `wikimedia/wikipedia` 20231101, last file of each language |
| News | `hotchpotch/multilingual_cc_news`, `ja`, nine files | `hotchpotch/multilingual_cc_news` (en, de), file 0; `CloverSearch/cc-news-mutlilingual` 2016/fr |
| Books | Aozora Bunko, `globis-university/aozorabunko-clean`, modern spelling | Project Gutenberg, `manu/project_gutenberg`, file 0 of each language |
| Web | CC-100, `range3/cc100-ja`, train_13 | OSCAR sample, `nthngdy/oscar-small` |
| Readings | NDL Lab furigana corpus of Aozora Bunko, copy `Calvin-Xu/Furigana-Aozora` | |

All from Hugging Face. Needs: pyarrow, fugashi, unidic-lite, simplemma.
