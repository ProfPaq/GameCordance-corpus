# PokéCorpus base: the tables (second build)

This branch holds data only. It is the output of step 1 of the GameCordance method (`drafts/proposed-method.md` in the project: clean the text and align the languages), run once on the whole of PokéCorpus so that later steps start from these tables and do not tokenize, correct or align the game text again. It is not meant to be merged into `main`.

It replaces the first build (branch `pokecorpus-base-data`, `build-2026-12-26/`), which counted many spellings and forms of one word apart. What the second build puts right is in the scripts' `README.md`, "Words written in more than one way". The tables were written again on the evening of 12-27, after a last round of corrections (spellings of two words told apart by the line, abbreviations with full stops, °C, printed sounds); the earlier state is in this branch's history. On 12-28 a few word forms were corrected (French *sucrée, sucrés* under *sucré* and *rusés* under *rusé*; German *verdächtigen* under *verdächtig*, *verbündeten* under *verbündeter*), and function words that are ordinary words in some lines got a form of their own there (*mine/noun*, *will/noun*, *like/verb*, French *son/noun*, German *gen/noun*). On 12-31 the kinds of text were corrected (21,641 lines; see `kinds.tsv.gz` below), the numbers of three moves, and a few word forms (short forms such as BTL and *résist.*, four Japanese misreadings).

- Scripts: branch `pokecorpus-base`, folder `tools/pokecorpus_base/` (commit `3bf8054`). Its `README.md` sets out every rule and where it comes from.
- Built 2026-12-26 to 12-27 from PokéCorpus (abcboy101/poke-corpus) commit `454bdc303e0b10f24035c36fe6b489b53b1f8513` (37 games, 1,180,628 messages) and PokeAPI commit `b5b860c21d16c158c53cf5a26bc576fac17ea1e9`.
- To fetch this branch alone: `git clone --branch pokecorpus-base-data-2 --single-branch https://github.com/ProfPaq/GameCordance-corpus.git`.

## What is where

```
build-2026-12-27/
  tables/<Game>/messages.tsv.gz        one row per message
  tables/<Game>/tokens_ja.tsv.gz       Japanese tokens (also tokens_en, tokens_fr, tokens_de, tokens_ko)
  tables/<Game>/align_<a>-<b>.tsv.gz   word alignment: ja-en, ja-fr, ja-de, ja-ko, en-fr, en-de, fr-de
  tables/corrections.tsv.gz            every correction, one line each
  tables/kinds.tsv.gz                  the kind of text of every message, and the story-and-lore flag
  tables/counts.json                   the counts below
  manifest/inventory.tsv               messages per game and file, and the versions each file has
  manifest/source_files.tsv            every PokéCorpus file read, with its SHA-256
  manifest/langid.tsv                  the language status of each version, per game
  manifest/ja_prep.tsv                 the Japanese source of each line and the respellings made, per game
  manifest/ja_katakana.tsv             speech in katakana that was respelled, with the first line of each
  manifest/ja_read_as_names.tsv        words with kanji that the tokenizer files under a name; they count as written
  manifest/reprints.tsv                the sizes of the reprint groups
  manifest/kinds.tsv                   the kinds per text unit, and how each was decided
  manifest/sounds_<lang>.tsv           interjections, cries, noises and function words (Japanese), which are no keywords, with the reason for each
  manifest/others.tsv                  the other franchises' files read for steps 3-5
  check/kana_check.tsv                 the kana corrections that rest on no Korean or Chinese evidence (step 1.3)
  SHA256SUMS                           checksums of the files above
steps35-2026-12-27/                    the results of steps 3-5 on these tables (see its README.md)
```

Text is UTF-8, tab-separated, without quoting; a tab or line break inside a field is a space.

## Columns

**messages.tsv.gz**: `uid` (the message ID; 131 IDs occur more than once in PokéCorpus, and their 135 later rows get `~2`, `~3`), `message_id`, `file` and `row` (where the line stands in PokéCorpus), `original` (the language the line was written in: `ja`, the language the Japanese file holds, or `ja?` where the Japanese text is not in the copy used), `ja_source` (the text the Japanese is counted from: `ja`, `ja-Hrkt`, or `reprint:<uid>` for a kana-only line counted from a later game's kanji text), the status of each version (`ja`, `ja-Hrkt`, `en`, `fr`, `de`: `own`, `cjk-script`, `foreign:<lang>`, `latin`, `placeholder`), `kind` (`dex` or `move` for the Pokédex entries and move descriptions of the type keyness work), `group` and `group_first` (the reprint group and its first message, by release order), `respellings` (the respellings made on the Japanese line).

**tokens_ja.tsv.gz**: `uid`, `i` (position), `surface`, `raw` (the tokenizer's form: the UniDic lemma, or a joined name such as `はかいこうせん〈move〉`), `pos`, `proper` (1 for a proper noun), `form` (the word the token counts under), `also` (a second word a split reading counts under), `fix` (what changed raw into form).

**tokens_en / fr / de.tsv.gz**: `uid`, `i`, `surface`, `raw` (lower case, or a joined name), `capital` (1 for a capital), `form`, `also` (the further words of a fused form: *gonna* counts as *go* and *to*), `fix` (among others `line`: decided by the words beside it; `stops`, `degree`, `joined`, `placeholder`, `printed`: see `signs.py`).

**tokens_ko.tsv.gz**: `uid`, `i`, `surface`, `form`, `tag` (Kiwi, content words only; Korean is evidence for the kana fix, not a counted language).

**align_<a>-<b>.tsv.gz**: `uid`, `links`: pairs `i-j`, token `i` of the first language with token `j` of the second, both directions combined (grow-diag-final-and). Only versions with status `own` are aligned.

**corrections.tsv.gz**: `game`, `uid`, `lang`, `i`, `raw`, `form`, `fix`.

**kinds.tsv.gz** (`tools/pokecorpus_base/kinds.py`): `uid`, `game`, `kind` (`dex`, `move`, `item`, `ability`, `dialogue`, `description`, `names`, `system`, `battle`; empty for messages with no text), `story_lore` (1 for the kinds rulebook 5.9a counts as story and lore: Pokédex, item, dialogue, description). The kinds are made by Claude: lists of the lines whose Pokémon, move or item the games themselves give, lines that repeat one of these with at least 80 % of their words, file names, a line classifier trained on the files named (its decisions are kept in the scripts' `inputs/unit_kinds.tsv`), and some files read by hand; of 1,598 text units held out of training, 1,547 (96.8 %) got the right kind. Known gap: 6,569 sentences of five words or more stand in files taken as lists of names; most are system text, some are story text.

## Counting from the tables

- Count a word by `form`. A token whose `form` is empty is not counted: it is the second half of a joined word, a repeated copy of a line inside one message (`fix` = `repeat`; XD), a code (`code`), or a word of another language.
- Count a language's own text by the versions whose status is `own` in `messages.tsv.gz`; the other statuses mark lines in another language or script, and placeholders.
- A reprint counts once: keep the first message of each `group`, or the messages of the game that first wrote it.
- Interjections, cries and noises are in the tables; `manifest/sounds_<lang>.tsv` lists the words to set aside for keywords. A form between asterisks (`*sigh*`, `*seufz*`) is a sound printed as it is heard, alone between two marks; the same word in a sentence has its ordinary form (`sigh`, `seufzen`).
- The text of a message is in PokéCorpus at the pinned commit (`file`, `row`). The surfaces of its tokens give the cleaned text.

## Counts

| | Count |
|---|---|
| messages | 1,180,628 |
| tokens ja | 7,655,549 |
| corrections ja | 358,811 |
| tokens en | 7,708,093 |
| corrections en | 190,303 |
| tokens fr | 7,589,348 |
| corrections fr | 757,842 |
| tokens de | 6,997,688 |
| corrections de | 208,397 |
| aligned ja-en | 815,792 |
| aligned ja-fr | 818,602 |
| aligned ja-de | 818,651 |
| aligned en-fr | 917,995 |
| aligned en-de | 918,525 |
| aligned fr-de | 934,101 |
| tokens ko | 3,729,551 |
| aligned ja-ko | 694,878 |
