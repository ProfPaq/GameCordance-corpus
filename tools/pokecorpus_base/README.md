# PokéCorpus base: step 1 done once

The scripts in this folder carry out step 1 of the GameCordance method (`drafts/proposed-method.md` in the project: clean the text and align the languages) on the whole of PokéCorpus. The user asked for this on 12-25: "I want you to only have to do step 1 once now, and never have to do it again for Pokémon. That means that we need to have a base to work on for future research on future runs." Later steps read the tables built here and do not tokenize, correct or align the game text again.

## Inputs (pinned)

| Input | Version |
|---|---|
| PokéCorpus (abcboy101/poke-corpus), `corpus/` | commit 454bdc303e0b10f24035c36fe6b489b53b1f8513 (22 December 2026; adds UNITE) |
| PokeAPI, `data/v2/csv` | commit b5b860c21d16c158c53cf5a26bc576fac17ea1e9 |
| General corpus word forms (`general_corpus/word_forms_en.tsv.gz`, `general_corpus_fr.tsv`, `general_corpus_de.tsv`) | branch `general-corpus`, tenth build (commit 8fbabab) |
| `tools/keyness/freq.py` (cleaning, Japanese tokens), `tools/keyness/forms.py` (dictionary forms) | commit 8fbabab |
| UniDic (unidic-lite 1.0.8 through fugashi), Kiwi (kiwipiepy 0.26), eflomal 2.0, JMdict (jamdict-data 1.5), hanja 0.15, OpenCC (python reimplementation 0.1.7) | as installed for the build |

`inputs/dex_move_lines.tsv` lists the Pokédex entries and move descriptions the type keyness work identified (message ID, game, kind, subject); some rules below apply to those lines only, because they were made and checked on them.

## Order of the scripts

`run.sh` runs them in order.

**Second build, 12-26.** The user on the first run's count of rare words: "That seems suspicious, though. That could be a case of minor variations of the same word not being grouped that arguably should be, similar to words of the same lemma being counted separately". That was so. Everything marked **(new, second build)** below puts it right.

| Script | Method | What it does |
|---|---|---|
| `read_corpus.py` | | Every message of every game. 131 message IDs occur more than once in PokéCorpus; their 135 later rows get `~2`, `~3` (the `uid`). Lines marked as localization tests are left out, as `freq.py` leaves them out. |
| `langid.py` | 1.1 | The language each version of a message is written in, and the message's original language (see below). |
| `name_lists.py` | 1.5 | (new, second build) The names of moves, items, abilities and Pokémon as the games' own lists write them (LEVIATOR, SOLARBEAM, Rare Candies). |
| `prep_ja.py`, `ja_kata.py` | 1.3, 1.7 | The Japanese text each message is counted from: kanji reprints, hand respellings, speech written in katakana. |
| `kanatag/train.sh` | 1.3 | (new, second build) The kana tagger: reads the words of text written in kana (its own `README.md`). |
| `tokenize_game.py` | 1.1, 1.5, 1.7 | Tokens in Japanese, English, French, German and Korean. |
| `lemmatize.py`, `wordforms.py`, `twoforms.py`, `spellings.py`, `apostrophes.py`, `hyphens.py` | 1.4, 1.7 | Dictionary forms of English, French and German; spellings under the word they stand for. |
| `notwords.py` | 1.1 | (new, second build) Tokens that are no words of their message: copies of a line inside one message, names of pictures, place-holders. |
| `reprints.py` | 1.1 | Reprint groups. |
| `kinds.py` | 3 | The kind of text of every message, and the story-and-lore flag of rulebook 5.9a. |
| `align.py` | 1.1 | Word alignment, both directions combined. |
| `kana_fix.py` | 1.2, 1.3 | Misread kana, decided by the other languages. |
| `ja_fixes.py` | 1.3–1.6 | The later fixes of the type keyness work, kanji compounds, split readings. |
| `fold_align.py` | 1.1 | (new, second build) The word links of such copies, moved to the first copy. |
| `check_kana.py` | 1.3 | The list of corrections to read. |
| `sounds.py` | 2.2 | (new, second build) Interjections, cries and noises, which are no keywords (rulebook 5.9a). |
| `tables.py` | | The tables. |

Steps 3–5, run on these tables on 12-26, are in `steps35/` (its own `README.md`).

## The rules, and where each comes from

Rules made by the user are in the rulebook (`rules/rulebook.md` in the project, 5.9a). The type keyness work turned them into code (branch `type-keyness-builders`, `tools/type_keyness/`). The scripts here copy that code where it applies and say so in their docstrings. Below, every place where this build does something that code did not is marked **(new)**, with its reason.

### Which text, in which language (1.1)

- **Japanese source.** The kanji text (`ja`) where the game has one, else the kana text (`ja-Hrkt`). Kana-only games: Red/Blue, Yellow, Gold/Silver, Crystal, Stadium 2, Ruby/Sapphire, Emerald, FireRed/LeafGreen, Diamond/Pearl, Platinum, HeartGold/SoulSilver, Ranch, Box, Dream Radar. Box and Dream Radar are **(new)**: the type keyness work had no lines from them. Colosseum, XD and Battle Revolution have kanji text in ruby (`{漢字|かんじ}`); `freq.clean` keeps the kanji, so they count as kanji games.
- **Gen 1–2 tile codes (new).** `\x60`, `\x6A` and the like stand for graphics such as the title-screen copyright. Their letters were read as words (x, A, F), so they are removed before cleaning.
- **Language of each line (new).** PokéCorpus files hold lines in other languages: foreign visitors who speak another language than the game (Platinum `pt.143.52`: English in the Japanese game, French in the English one), the foreign-language Pokédex of Diamond/Pearl to Black 2/White 2 (the same English, French, German, Italian and Spanish entries in every file), untranslated Japanese left in translation files, UNITE's China-only lines in Chinese, and placeholders ("Goal dummy text"). Each version gets a status: `own`, `cjk-script`, `foreign:<lang>`, `latin`, `placeholder`. The message's original language is `ja`, the language of the text the Japanese file holds, or `ja?` when the game's Japanese text is not in the copy used (Stadium, and messages without a Japanese row). Latin-script languages are told apart by function words that the five languages do not share; a version counts as foreign only with at least two such words and none of the file's own language, or with three times as many.
- **Words in Japanese, Chinese or Korean script inside an English, French or German line (new)** are not tokens of that language.
- Only versions with status `own` are aligned and used as evidence for the kana fix. The tables keep every version with its status, so that counts can leave the others out.

- **Lines that one message holds several times (new, second build, 12-27)** (`notwords.py`, "repeat"). A message ID of XD can hold the same line from several of the game's files, one after the other (`pocket_menu.fdat`, `pocket_menu_00000002.fdat`): 738 English messages, 383 of them with the line twelve times. The first build counted every copy. Now the first is counted, and a later one only when it is another text (less than 80 % of the words of the larger one shared).
- **Codes in plain letters (new, second build, 12-27)** (`notwords.py`, "code"). Legends: Z-A writes the name of a picture into the line (`[VAR BD0A(000A)]Text_icon1`, the mark over a speaker; `ZL`, a button), My Pokémon Ranch has place-holders (`%ls`), and Looker's journal blanks out its dates (*the XXth day of the XXth month*). These are not counted. *P★DA* (Colosseum, XD) is one word, not *p* and *da*.
  Both were found with three lists of the counted text: words that hardly ever stand apart, Latin words that stand alike in all four versions of a line, and words that touch a character of a code in the file.
- **Kinds of text read by hand (new, second build, 12-27)** (`inputs/kinds_by_hand.tsv`, `kinds.py`). The line classifier had taken the shop and event messages of UNITE, the news of Sleep and the data lines of TCG Pocket's cards for dialogue, and Stadium's move descriptions for descriptions.

### Words written in more than one way (new, second build)

| What was counted apart | Example | Where it is put right |
|---|---|---|
| Japanese words in kana, cut in pieces or read as another word | さいきょう (*saikyō*) as 際 + 今日, now 最強; つかった (*tsukatta*) as 浸かる, now 使う | `kanatag/`, `kana_fix.py`, `ja_fixes.py` |
| Names in katakana, read as the plant or thing of that name | ミアレ (Lumiose) as 御生, アララギ (Juniper) as 蘭, カツラ (Blaine) as 鬘 (wig) | `kanatag/tables`; `ja_fixes.py`, step 7h |
| Japanese words written with other kanji or endings | 子守唄 and 子守歌 (*komoriuta*, lullaby); 釣る (*tsuru*, to fish) under 吊る, 釣る and 釣れる | `inputs/word_forms_ja.tsv`, reason "spelling" |
| Robots, ghosts and foreigners who speak in katakana; single words in katakana | スベテ, ウレシイ, オヤブン (親分) | `ja_kata.py`, `inputs/word_forms_ja.tsv` |
| Words with kanji read as a person's name | 王子 (prince) as オウジ, 花園 as ハナゾノ | `ja_fixes.py`, step 7f |
| Wrong or missing dictionary forms | German *oft* under *Ofen*, *machen* under *mach*; English *fishing* apart from *fish*; French *baissée* | `inputs/word_forms_<lang>.tsv` through `wordforms.py`; how they were made: `word_forms/README.md` |
| Word forms that are part of one word and a word of their own as well, filed there whatever the line says | English *you left the lab* under *left*, *that means* under *means*; French *il est parti* under *parti* (a political party), *en regardant* under *regardant* (fussy); German *meine Bleibe* (my dwelling) under *bleiben*, *ich kämpfe* under *Kampf*, *die Macht* under *machen* | `twoforms.py`, `inputs/two_forms.tsv` |
| Misspellings, dialect, accents, lisps, drawn-out and broken-off words | *mornin'*, *thizzz*, *whaaat*, French-accented German *abär*, カ…カセキ | `spellings.py`, `inputs/spelling_variants.tsv`; `ja_fixes.py` for Japanese |
| Compounds spelled with and without a hyphen; words spelled out in syllables or letters; French compounds in the plural | German *Link-Tausch* and *Linktausch*, French *rendez-vous* and *rendezvous*; *su-per*, *h-e-l-l-o*; *grands-pères* apart from *grand-père* | `hyphens.py` (French, German), `spellings.py` (English) |
| Words with an apostrophe, cut in two | *o'clock*, *aujourd'hui*, *Ch'ing* | `apostrophes.py` |
| Words cut at the end of a line or by a code | *expe-/rience*, *Dresseu[r/se]* | `toklib.py`, `inputs/line_breaks.tsv`, `config.codes` |
| Words the game stores as a code | *#MON* (POKéMON) read as *mon*, そろ`<TTE>`る as そろ + る, *PKMN* | `config.codes` |
| Names in capitals, without accents, in an old spelling or in the plural | *LEVIATOR* (Léviator), *SOLARBEAM* (Solar Beam), *Pokébälle*, きずぐすり (キズぐすり) | `name_lists.py`, `joinnames.py` |
| Lines in a language the game does not speak there | English lines in the French file | `langid.py`, `inputs/restored_lines.tsv` |
| Lists of names inside dialogue files | the six nicknames of every Stadium 2 trainer | `kinds.py`, rule 5 |

**Function words with a meaning (new, second build, 12-27).** A Japanese word is set aside by its part of speech where more than half of its uses are grammatical, counted in the texts of steps 3–5 with each line once. `inputs/ja_content_words.tsv` lists seven words that keep their meaning all the same (大きな *ōkina*, big; 臭い *kusai*, smelly).

Interjections, cries and noises are left as they are spelled, but `sounds.py` lists them, and steps 3–5 set them aside: rulebook 5.9a, "Interjections and other onomatopoeia are not keywords". A Japanese kana word that no word list has is a cry only when the English word linked to it is a cry or a noise, or when it stands in lines of kana whose English version holds no ordinary word (オハ, Paaa). Words of a word list count as cries too where they are only ever spelled with a drawn-out letter and stand alone (*Phooo*, not *pho*, a soup), or where they stand in lines whose Japanese version is all cries: 493 such English, French and German words were listed and read, and all but 54 set aside (`inputs/latin_cries.tsv`: *peli* as Wingull says it, *Robben* as Spheal does).

### Tokens and joined words (1.1, 1.5)

As the type keyness builders count them (`rebuild5.py`, `align_prep.py`), on all text: `freq.clean`; line-break hyphens repaired; official move, ability, item and Pokémon names, type compounds and the 11 game terms joined into one token in all four languages (`joinnames.py`; rulebook 5.9a, 12-20 and 12-22); Japanese by `tokens_ja` (UniDic, katakana runs joined), the words written in kana by the kana tagger (`kanatag/`, second build); French and German hyphenated words whole, English *Mega* + a capitalized word one term (rulebook 5.9a, 12-20); German noun *Blasen* apart from the verb *blasen*. Korean: Kiwi, content words only, as `ko_prep.py`.

**Codes that stand for words (new, second build).** `freq.clean` takes every code out, and with some of them the word went too. `config.codes` writes them out first, for every script that reads the text: in Red/Blue to Crystal `#` is POKé in the translations and ポケモン in Japanese (*mon* had stood about 6,000 times apart from *pokémon*), and Japanese tiles print whole words or endings (`<WATASHI>`, `<TTE>`); in Ruby/Sapphire to Emerald `[POKEBLOCK]` is the word POKéBLOCK (791 times); in Diamond/Pearl to Black 2/White 2 PKMN is written with two signs; in Brilliant Diamond/Shining Pearl, Pokopia and other new games the forms for a boy or a girl, for one or several, stand inside a code, and the first (boy, singular) is counted. Endings in brackets (*un(e)*, *Set(s)*) are left off. `read_corpus.py` and `tables.py` keep the text as PokéCorpus has it.

**Which names count as names (new, second build).** `joinnames.py` used PokeAPI's names, which are those of the newest game. `name_lists.py` adds the names as each game's own lists write them. And a move, item or ability whose name is one ordinary word (at least one use per million words in the general corpus) counts as the name only where the Japanese line names the same thing, where the line itself says so (*the move Stockpile*), or where an old game prints it in capitals: *Egg* had counted as the sandwich topping of Scarlet and Violet in 490 lines about Pokémon Eggs.

### Japanese corrections (1.2, 1.3, 1.5, 1.6)

In this order:

1. **Kanji reprints** (rulebook 5.9a, 12-21): a kana-only line whose text is the kana text of a line of a game with kanji text is counted from that line's kanji text (`reprint_kanji.py`; here the earliest such game in release order). **(new)** The reprint's text must hold kanji: HOME gives the old kana Pokédex entries as its kanji text as well, and lines counted from such a "reprint" missed the respellings of the kana-only games.
2. **Hand respellings** of 12-18 to 12-20 (`ja_respell.py`, copied from `kana_fix.py`, `kana_fix3.py`, `ja_fix2.py`, `hana_fix.py`, `kana_fix5.py`), each in its original scope: kana-only games, all games, all games but HOME and Bank, or Pokédex entries and move descriptions. **(new)** The respellings replace a stretch of kana wherever it stands, also inside a longer word: しんりょく (*shinryoku*) → 深緑 inside せいしんりょく (*seishinryoku*, mental strength), えんしんりょく (centrifugal force) and すいしんりょく (propulsion); ほうし → 胞子 (spores) inside かいほうして (*kaihō shite*, releasing); とりポケモン → 鳥ポケモン inside ハエとり (fly-catching). The check of 12-26 found 14 such misfires; `ja_respell.REPAIR` puts them right.
3. **The kana fix** (rulebook 5.9a, 12-21; `kana_relabel.py`, unchanged in its rules): kana spellings from the hand table, split compounds, homophones, the same sentence elsewhere, each decided by at least two of the aligned English, French, German and Korean words, the Korean line, the Chinese line and the Japanese words around it. One evolution line or move of the type keyness work counts as one reprint group here. **(new)** Auxiliaries and particles are not relabelled as homophones: on all of PokéCorpus the vote turned the auxiliary ない (*nai*, not) into 無い (to be absent) in 10,968 lines, たい (want to) into 対, and the particle かい into 回. **(new, second build)** Two changes after the check of step 1.3 on the second build, where the kana tagger already reads most kana right, so that little was left for this fix to correct and 2,010 of the 2,978 corrections read were wrong:
   - *Words the games write in kana even where they use kanji* (いつ 何時, くれる 呉れる, これ, どれ, よって; 1,010 words) had no evidence of their own, because evidence was taken from kanji only. They lost to any other word with two votes: いつ (*itsu*, when) went to 一 (one) 1,199 times. Their translations and neighbours are now taken from the lines that have kanji.
   - *Blocked corrections*: 83 kinds read and found wrong in every line are never made (`BLOCK` in `kana_fix.py`), such as ご (御) → 後 in ご注意ください, or はっしゃする → 発する.
4. **The two fixes from the check of 12-22** (`kana_check13.py`): 滴 (*teki*, drop) is not relabelled 敵 (enemy); あつい (*atsui*) relabelled 暑い (hot weather) becomes 熱い where the English line is about hot things. **(new)** Also where it is about the heat of a fight (heart, soul, passion, blaze, spirit, get hot).
4b. **The fixes from the check of 12-26 (new)** (`ja_fixes.check26`): the check of step 1.3 on all of PokéCorpus. Corrections put back where they were wrong in every line read (分ける → 訳, 負ける → 敗, 離す → 放す and eight more), or in the lines a rule picks out (ように kept as 様, not 用; じぶんじしん as 自身, not 自信; はじめた as 始める); and joins made whole (し + てんのう → 四天王, the Elite Four; と + しょ + かん → 図書館; かい + せん → 回戦 in the Battle Dome; すな + じごく → 砂 + 地獄). UniDic files 帰る (*kaeru*, go home) under 返る, so a kana かえる relabelled 返る is left as it is. Names the games write in katakana are put back wherever the kana fix relabelled them as words, also where Korean agreed (the Korean names translate them: テンガン Mt. Coronet is 천관산, トバリ Veilstone is 장막시티): テンガン, トバリ, イッシュ (Unova), エイチ (Lake Acuity), イワヤマ (Rock Tunnel), ノゾミ, ヒガシ, マイル.
5. **The hand rules of 12-22** (`kana_hand.py`).
6. **Dictionary-form corrections** (`rebuild5.py`): SURF_JA for every token; REMAP_JA and MERGE_JA for tokens written in kana only **(new: the type keyness work applied them whatever the spelling; a word the game writes in kanji is read from its kanji)**.
7. **Kanji compounds whole** (rulebook 5.9a, 12-22; `compound_join.py`): two or three neighbouring tokens written all in kanji whose joined spelling is a JMdict headword. **(new, second build)** The same compound written in kana counts as the lines with kanji write it, so that both spellings file under one word: じてんしゃ (*jitensha*) as 自転車, but わたしたち (*watashi-tachi*, we), おかね (*okane*, money) and ギンガだん (*Ginga-dan*, Team Galactic) as two words, because those lines write 私たち, お金 and ギンガ団 more often than 私達, 御金 and 銀河団. A compound that no line with kanji has is joined, unless a part of it is お/ご, たち, ら, さま or ども.
7a. **Words cut in pieces (new, second build)**: two to four neighbouring kana tokens, none of them a particle, an auxiliary or a verb like する, whose joined kana (five letters or more) spells a word that the lines with kanji have whole: かんがえ + なおす → 考え直す (*kangaenaosu*, reconsider), じつりょく + しゃ → 実力者 (*jitsuryokusha*).
7b. **Broken-off words (new, second build)**: one or two letters that the next word begins with, standing alone before a pause (カ…カセキ), are no word of their own.
7c. **The hand tables of the kana tagger (new, second build)** (`kanatag/tables`), once more at the end, for what the kana fix or the fallback of the tokenizer brought back.
7d. **Cries (new, second build)**: where the English line is nothing but cries (`sounds.py`), a run of kana stays as written: ぶももっ (*bumomo*, "Bumomo!") has no 桃 (*momo*, peach) in it.
7f. **Words with kanji read as a name (new, second build)**: UniDic files 王子 (*ōji*, prince) as the name オウジ in 174 lines and as the word in 16, 花園 (*hanazono*, flower garden) as ハナゾノ in 110 of 129. Such a token counts as it is written.
7g. **Words written in another way (new, second build)** (`inputs/word_forms_ja.tsv`, 1,193 forms, made by `word_forms/ja_kana.py`): ordinary words in katakana (オヤブン under 親分, *oyabun*, boss), short speech in katakana (タチサレ under 立ち去る, *tachisaru*, begone), drawn-out and shouted words (ストーップ under ストップ, *sutoppu*, stop; ダイゴッ under ダイゴ, *Daigo*, Steven), a word with its particle (さまの under 様), and one word with two spellings in kanji (子守唄 under 子守歌).
7h. **Names in katakana (new, second build)** (`NAMEWORD` in `ja_fixes.py`): names of people, places and groups that the tokenizer files under an ordinary word count as they are written: カツラ (*Katsura*, Blaine; 鬘 is a wig), シオン (*Shion*, Lavender Town; 子音 is a consonant), ギンガ (*Ginga*, Team Galactic). Found by comparing the games' own lists of names and the speakers' names with the English line; short names only where the English line has the English name (カイ *Kai*, Irida; 海 is the sea).
7i. **Misread kana (new, second build)**: every word with kanji that the text has only in kana, and whose English line holds none of its dictionary meanings, was read with its line: 728 rare words and 415 others. 292 lines (`inputs/ja_misread.tsv`) and 188 words (`inputs/ja_misread_words.tsv`) held no such word: わしの まごは (*washi no mago wa*, my grandson) had been cut so that ごは read 語派 (a branch of languages); こーゆー (*kō yū*, such) read 公有 (publicly owned). They count under the right word, or not at all if they are a cry or a particle. (12-27) The 815 rare words in kana that no word list has and that are no row of known words were read too: 110 count under a word (words cut by a dash or a wavy line, クリスタルバ−ジョン *Kurisutaru Bājon*; speech in katakana, ソダッタ *sodatta*, grew; slang endings, ダッセー for ださい *dasai*, lame), 98 are pieces of words, the kana table read aloud or speech without teeth and are not counted, and 327 are cries, noises or exclamations (`inputs/ja_cries.tsv`). Then the 445 rare words in kana that sound like a native word: 81 count under that word or another (ヒトツ *hitotsu*, one; スキ *suki* as 隙, an opening; アトデ *ato de*, later), 35 are not counted, 77 are cries, and the rest are names of people or stand as they are.
7j. **Forms read right in one place and wrong in another (new, second build, 12-27)** (`inputs/ja_written_as.tsv`, 284 rows, made by `word_forms/mk_written.py`; step 6j of `ja_fixes.py`): のせいで (*no sei de*, because of) read as 生 or 星 is 所為, しょうがない (*shō ga nai*, it can't be helped) is 仕様, つまらない is 詰まらない, 撒く (*maku*, to scatter) stands apart from 巻く (to wind). A row can ask for the word before or after, or for a word in the English line. Found with two lists: word forms translated unlike the other forms of their word, and kana forms whose English line rarely holds a meaning of the word.
7e. **Words in Latin letters (new, second build)** count as one word whatever their case and width (Trade, TRADE). Four or more in a row are a sentence in another language, not Japanese words: the visitors of Black 2/White 2 and the television programme that teaches English.
8. **Split readings under both words** (rulebook 5.9a, 12-22): the four lines found in the check of 12-22.

### English, French and German dictionary forms (1.4)

`forms.py` with the extras the type keyness builders passed to it, then REMAP_L (one spelling, two words, decided by the line) and FIX5 (`rebuild5.py`).

**FIX5 outside Pokédex entries and move descriptions (new).** FIX5 was made from the Pokédex and move lists, and on all text it misfires: English *f* → *fahrenheit* in "B F" and in the copyright line, *ski* → *sky* in "ski slopes", *rug* → *rugged* for Pokopia's rugs; French *porte* → *porter* for "la porte" (the door), *tenue* → *tenir* for clothes, *donnees* → *donner* for "CENTRE DE DONNEES"; German *d* dropped in "JOHN D KRAFT", *v* → *volt* in the name-entry alphabet, *raub* → *rauben* for the noun, *ränke* → *ranke*. So FIX5 applies as it stands to Pokédex entries and move descriptions only (with *ski* → *sky* only from *skies* and *rug* → *rugged* only from *rugged*). Elsewhere only the entries in `latin_fixes.GENERAL` apply (stat abbreviations, region genitives, inflected forms the lemmatizer leaves, lemmatizer artefacts), and the ordinal and unit fragments in `latin_fixes.DIGIT` apply only right after a digit (1st, 2e, 10°F, 10%iger).

**One word, one dictionary form (new, second build).** Inflected forms of one word that went to two words, and dictionary forms that are no words, are put right in `inputs/word_forms_<lang>.tsv` (`word_forms/cons6.py`): *spéciale* counts under *spécial*, *bunte* under *bunt*, *shelves* under *shelf*. Three German and French spellings stand for two words each and are decided by the English line: *Krieg* (war) or *kriegen* (to get), *Liebe*, *lieb* or *lieben*, *nouvelles* (news) or *nouveau* (new).

**Word forms that belong to two words (new, second build, 12-27)** (`twoforms.py`). `forms.py` gives a word form one dictionary form for the whole corpus. Where a verb form is also a word of its own, that filed whole tenses apart from their verb: 884 of the 1,064 counted uses of *left* are the verb *leave*, all but some 60 of *means* are *mean*, and French *parti* is the verb *partir* in 660 of 710. The words beside the form now decide. English: *left*, *means*, *remains*, *lives*, *leaves*; the French, German and Japanese versions help with *left*, *lives* and *leaves*. French: past participles (116 forms) are the verb after a form of *avoir* or *être*; present participles (500) are the verb after *en*, after a weak pronoun, or before an object. German (312 forms): the capital decides, since a noun has one and a verb or an adjective has none (*Macht*, *macht*; *Bleibe*, *bleibe*; *Jungen*, *jungen*); at the beginning of a sentence the next word does; an infinitive with an article counts as the verb (*beim Kämpfen*). Samples of 120 to 190 changed uses per language were read: about 2 in 100 were wrong. Other spellings with two words in English and French (*lead*, *tear*; *porte*, a door or carries) are not told apart: the method, step 1.3, wants a rulebook rule first.

### Spellings (1.7)

Rulebook 5.9a (12-08): misspellings, dialect spellings and drawn-out words count under the standard spelling, fused forms are split into their words, *ain't* and invented-language words stay as written. `spellings.py` **(new)**: stutters (*W-w-what*, *J-je*, *I-ich*), drawn-out words (*whaaat*, *trooop*, *gaaanz*), English *-in'* for *-ing*, *'em*, *ya*, *'cause*, *cuz*, German *nich*, *nix*, *is*, *nen* (under their dictionary forms *nicht*, *nichts*, *sein*, *ein*; 12-26: *is* and *nen* had been counted under *ist* and *einen*), French *p'tit*, and the English fused forms *gonna*, *wanna*, *gotta*, *kinda*, *sorta*, *outta*, *lemme*, *gimme*, *dunno*, *c'mon*, *y'all*. Japanese drawn-out speech is read by the kana tagger (すっごーい → 凄い, しまーす → します; second build). **(new, second build)** English words spelled out in syllables or letters (*PER-FECT*, *H-e-l-l-o*) are one word; French verb + pronoun forms (*laisse-moi*) are the verb and the pronoun (rulebook 5.9a, 12-26: "Agreed."). French and German compounds that the games spell with and without a hyphen count under the spelling they use more (*Link-Tausch* 125 times, *Linktausch* 90), and words spelled out in syllables or letters under the word (`hyphens.py`).

### Reprint groups

Two lines are one text when their sets of Japanese words overlap by at least 80 % of the larger set (as the type keyness work measured it for Pokédex entries of one Pokémon), or are the same sequence of words. Lines with fewer than 5 different words join only by being the same sequence. Lines without Japanese join by their English words. A group's first line is the one of the earliest game in release order (`config.ORDER`).

### Alignment

eflomal in both directions, combined with grow-diag-final-and (`align_run.py`): Japanese with English, French, German and Korean; English with French and German; French with German. Japanese and Korean by the tokenizer's forms, the others by their dictionary forms. A pair of lines that recurs is aligned once. **(new)** eflomal samples at random, and its Python interface takes no seed: a second run gives slightly different links and, through the votes, a slightly different kana fix. The tables hold the run that the check of 12-26 read; later steps read the tables and do not align again.

## Outputs

`tables.py` writes, per game, `messages.tsv.gz`, `tokens_<lang>.tsv.gz` and `align_<a>-<b>.tsv.gz`, and over all games `corrections.tsv.gz` (one line per correction). Columns are described in its docstring. The tables of the second build are on branch `pokecorpus-base-data-2` of this repository (folder `build-2026-12-27/`, with the manifest, the check list of step 1.3 and checksums), kept off `main` because they hold the full cleaned game text. The first build is on branch `pokecorpus-base-data` (`build-2026-12-26/`); nothing here reads it any more.
