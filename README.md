# PokéCorpus base: the tables

This branch holds data only. It is the output of step 1 of the GameCordance method (`drafts/proposed-method.md` in the project: clean the text and align the languages), run once on the whole of PokéCorpus so that later steps start from these tables and do not tokenize, correct or align the game text again. It is not meant to be merged into `main`.

- Scripts: branch `pokecorpus-base`, folder `tools/pokecorpus_base/` (commit `4671ae9`). Its `README.md` sets out every rule and where it comes from.
- Built 2026-12-26 from PokéCorpus (abcboy101/poke-corpus) commit `454bdc303e0b10f24035c36fe6b489b53b1f8513` (37 games, 1,180,628 messages) and PokeAPI commit `b5b860c21d16c158c53cf5a26bc576fac17ea1e9`.
- To fetch this branch alone: `git clone --branch pokecorpus-base-data --single-branch https://github.com/ProfPaq/GameCordance-corpus.git`. A full clone of the repository downloads it too (about 310 MB).

## What is where

```
build-2026-12-26/
  tables/<Game>/messages.tsv.gz        one row per message
  tables/<Game>/tokens_ja.tsv.gz       Japanese tokens (also tokens_en, tokens_fr, tokens_de, tokens_ko)
  tables/<Game>/align_<a>-<b>.tsv.gz   word alignment: ja-en, ja-fr, ja-de, ja-ko, en-fr, en-de, fr-de
  tables/corrections.tsv.gz            every correction, one line each
  tables/counts.json                   the counts below
  manifest/inventory.tsv               messages per game and file, and the versions each file has
  manifest/source_files.tsv            every PokéCorpus file read, with its SHA-256
  manifest/langid.tsv                  the language status of each version, per game
  manifest/ja_prep.tsv                 the Japanese source of each line and the respellings made, per game
  manifest/reprints.tsv                the reprint groups
  tables/kinds.tsv.gz                  the kind of text of every message, and the story-and-lore flag (added 12-26)
  manifest/kinds.tsv                   the kinds per text unit, and how each was decided (added 12-26)
  check/kana_check.tsv                 the kana corrections that rest on no Korean or Chinese evidence (step 1.3)
  SHA256SUMS                           checksums of the files above
steps35-2026-12-26/                    the results of steps 3-5 on these tables (added 12-26; see its README.md)
```

Text is UTF-8, tab-separated, without quoting; a tab or line break inside a field is a space.

## Columns

**messages.tsv.gz**: `uid` (the message ID; 131 IDs occur more than once in PokéCorpus, and their 135 later rows get `~2`, `~3`), `message_id`, `file` and `row` (where the line stands in PokéCorpus), `original` (the language the line was written in: `ja`, the language the Japanese file holds, or `ja?` where the Japanese text is not in the copy used), `ja_source` (the text the Japanese is counted from: `ja`, `ja-Hrkt`, or `reprint:<uid>` for a kana-only line counted from a later game's kanji text), the status of each version (`ja`, `ja-Hrkt`, `en`, `fr`, `de`: `own`, `cjk-script`, `foreign:<lang>`, `latin`, `placeholder`), `kind` (`dex` or `move` for the Pokédex entries and move descriptions of the type keyness work), `group` and `group_first` (the reprint group and its first message, by release order), `respellings` (the hand respellings made on the Japanese line).

**tokens_ja.tsv.gz**: `uid`, `i` (position), `surface`, `raw` (the tokenizer's form: the UniDic lemma, or a joined name such as `はかいこうせん〈move〉`), `pos`, `proper` (1 for a proper noun), `form` (the word the token counts under), `also` (a second word a split reading counts under), `fix` (what changed raw into form).

**tokens_en / fr / de.tsv.gz**: `uid`, `i`, `surface`, `raw` (lower case, or a joined name), `capital` (1 for a capital), `form`, `also` (the further words of a fused form: *gonna* counts as *go* and *to*), `fix`.

**tokens_ko.tsv.gz**: `uid`, `i`, `surface`, `form`, `tag` (Kiwi, content words only; Korean is evidence for the kana fix, not a counted language).

**align_<a>-<b>.tsv.gz**: `uid`, `links`: pairs `i-j`, token `i` of the first language with token `j` of the second, both directions combined (grow-diag-final-and). Only versions with status `own` are aligned.

**corrections.tsv.gz**: `game`, `uid`, `lang`, `i`, `raw`, `form`, `fix`.

**kinds.tsv.gz** (added 12-26, `tools/pokecorpus_base/kinds.py`): `uid`, `game`, `kind` (`dex`, `move`, `item`, `ability`, `dialogue`, `description`, `names`, `system`, `battle`; empty for messages with no text), `story_lore` (1 for the kinds rulebook 5.9a counts as story and lore: Pokédex, item, dialogue, description). The kinds are made by Claude: known lines, file names, and a line classifier trained on the files named; of 1,593 text units held out of training, 1,554 (97.6 %) got the right kind.

## Corrections after the build

- **12-26, German `is` and `nen`.** The spelling rule of step 1.7 counted the dialect spellings *is* and *nen* under *ist* and *einen*, which are not dictionary forms; they now count under *sein* and *ein* (1,698 and 363 tokens; `spellings.py` on branch `pokecorpus-base`). Changed: `tokens_de.tsv.gz` of 24 games and `corrections.tsv.gz`. The word alignment was not run again: it links positions, and the positions are unchanged.

## Counting from the tables

- Count a word by `form`. A token whose `form` is empty is counted in the token before it (the second half of a joined compound), or not counted.
- Count a language's own text by the versions whose status is `own` in `messages.tsv.gz`; the other statuses mark lines in another language or script, and placeholders.
- A reprint counts once: keep the first message of each `group`, or the messages of the game that first wrote it.
- The text of a message is in PokéCorpus at the pinned commit (`file`, `row`). The surfaces of its tokens give the cleaned text.

## Counts

| | Count |
|---|---|
| Messages | 1,180,628 |
| Japanese tokens | 7,780,355 |
| English tokens | 7,795,732 |
| French tokens | 7,676,786 |
| German tokens | 7,008,338 |
| Korean tokens (content words) | 3,729,610 |
| Corrections: Japanese, English, French, German | 181,912; 29,478; 28,685; 24,404 |
| Messages aligned: ja-en, ja-fr, ja-de, ja-ko | 815,033; 817,629; 818,009; 694,591 |
| Messages aligned: en-fr, en-de, fr-de | 920,578; 921,100; 936,710 |
