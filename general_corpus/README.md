# General corpus tables (trial, thirteenth build, 28 December 2026)

Word counts from general text in Japanese, English, French and German, as the reference for keyness against general language. Trial build; nothing on the wiki rests on it yet. How it is built, and from which sources: `tools/general_corpus/README.md`. The source text itself is not in this repository.

- `general_corpus_<language>.tsv`: one row per word with 40 or more uses. Function word (yes/no); everyday level (core, common, neither, cannot tell); general rate per million words (of the four sources, highest and lowest dropped, the other two averaged); rate per source; neighbour flag with the rate without the flagged pair. Japanese also: part of speech, rate in subtitles (not part of the general rate), reading flag and the readings found in the furigana corpus. A row with a space in it (Japanese: part of speech 連語) is a pair of words counted as one; `written_as` gives its usual spelling.
- `form_counts_<language>.tsv.gz` (English, French, German): the uses of every word form under every dictionary form, per source and with a capital. *left*: 27,109 uses under *leave*, 7,953 under *left*. With this file a row can be taken apart exactly.
- `word_forms_<language>.tsv.gz` (English, French, German): every word form with 5 or more uses, its uses, and how many of them have a capital. `tools/keyness/forms.py` can borrow these figures (`load_word_forms()`).
- `neighbours_<language>.tsv.gz`: pairs of words standing directly next to each other, 5 times or more; total and count per source.
- `examples_<language>.tsv.gz`: up to two sentences per source for each word, for checking a count by reading. The sentence is given for the encyclopedia (Wikipedia, CC BY-SA; the article title is in `credit`) and for books (Aozora Bunko works whose copyright flag is "none"; Project Gutenberg). For news and web only the file, the row or line range and the sentence number are given, not the text.
- `pairs_<language>.tsv`: the pairs counted as one word, with the joining round that added them. They are written in the forms of the build that found them; the build puts them under today's forms.
- `two_form_candidates.tsv`: 272 frequent spellings with two dictionary forms that the eleventh build found (English *shot*, French *presse*, German *Dichter*). `decided_in_the_sentence`: the thirteenth build decides 202 of them by the words beside them; the other 70 count under one form, given in `counts_as`. `evidence` says how the share of the other form was found: lines read, the word before it (French), or its capital (German). The German rows were not read one by one. `meaning`: whether the two words mean the same (`same`: they can stay under one form), something different (`different`: they must be separated), or partly both (`both`); judged by Claude, `meaning_from` says on what.
- `forms_differing_from_games.tsv`: the 164 word forms that count under another word here than in the game text (branch `pokecorpus-base`, commit 4d73a73), with the uses on both sides. Mostly abbreviations of game terms (*att*, *lv*) and words found in the game text only in lines of another language (*usa*, *dice*), which its analysis leaves out.

## How words are counted

Japanese: `tokens_ja()` in `tools/keyness/freq.py` (UniDic dictionary forms, runs of katakana joined into one word with part of speech 複合, numbers left out). Unchanged since the eleventh build.

English, French, German: `tools/keyness/sentence_forms.py` reads whole sentences.

- One agreed dictionary form per spelling, for general text and game text alike: `tools/keyness/word_forms_<language>.tsv`, looked up by `tools/keyness/forms.py`.
- Spellings with two dictionary forms (*left*, *parti*, *Kämpfe*) by the words beside them: `tools/keyness/twoforms.py`, `french_readings.py` and `german_readings.py` with the lists in `tools/keyness/inputs/`, the rules of branch `pokecorpus-base`, commit 4d73a73 (52 English spellings, 2,660 French, 651 German).
- Function words that are ordinary words in some lines (*mine*, *will*, French *son*, German *Gene*): `tools/keyness/content_readings.py`, by the words beside them. The ordinary word is a row of its own, written with its part of speech (*mine/noun*, *like/verb*), and is not a function word; the plain row (*mine*) is the function word.
- Words cut at an apostrophe under the full word (*l'* → *le*, *won't* → *will* and *t*, *aujourd'hui* whole); French verb + pronoun under both, noun + *-ci*/*-là* under the noun.
- Abbreviations in capitals (*US*, *AIDS*) and *United*, *Vereinigte*, *Nations unies* in names apart from the words spelled like them.
- Abbreviations with full stops and signs as in the game text: *K.O.* as *ko*, °C as *celsius*; English *Wi-Fi* as *wifi*, *e-mail* as *email*.
- All words are lower-cased, German nouns too.

Function words: `tools/keyness/function_words.tsv`, one list per language, read by hand; one mark per spelling. Particles, auxiliaries, conjunctions, pronouns, prepositions, articles, interjections, pieces left by an apostrophe. A Japanese prefix or suffix with a meaning of its own (炎 *honō*, 店 *mise*) is not on it.

Known limits: Japanese is counted by spelling, not by reading; words of another language inside a line are still in; the news and web sources hold some advertising; the neighbour rules are wrong in 8 % of the English, 2 % of the French and 2 % of the German lines read (200 each). German *mögen/verb* (to like) also holds the older use of *mag*, *mochte* for "may".
