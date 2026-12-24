# General corpus tables (trial, ninth build, 24 December 2026)

Word counts from general text in Japanese, English, French and German, as the reference for keyness against general language. Trial build; nothing on the wiki rests on it yet. How it is built, and from which sources: `tools/general_corpus/README.md`. The source text itself is not in this repository.

- `general_corpus_<language>.tsv`: one row per word with 40 or more uses. Function word (yes/no); everyday level (core, common, neither, cannot tell); general rate per million words (of the four sources, highest and lowest dropped, the other two averaged); rate per source; neighbour flag with the rate without the flagged pair. Japanese also: part of speech, rate in subtitles (not part of the general rate), reading flag and the readings found in the furigana corpus. A row with a space in it (Japanese: part of speech 連語) is a pair of words counted as one.
- `neighbours_<language>.tsv.gz`: pairs of words standing directly next to each other, 5 times or more; total and count per source.
- `examples_<language>.tsv.gz`: up to two sentences per source for each word, for checking a count by reading. The sentence is given for the encyclopedia (Wikipedia, CC BY-SA; the article title is in `credit`) and for books (Aozora Bunko works whose copyright flag is "none"; Project Gutenberg). For news and web only the file, the row or line range and the sentence number are given, not the text.
- `pairs_<language>.tsv`: the pairs counted as one word, with the joining round that added them.

Words are counted as `tools/keyness/freq.py` counts game text. Japanese: UniDic dictionary forms, runs of katakana joined into one word (part of speech 複合), numbers left out. English, French, German: dictionary forms from simplemma, with general rules for the errors the type-keyness lists corrected by hand (English forms in -ing filed under an unlikely word in -e; German nouns turned into verbs; German capitals decided by how the word is mostly written).

Known limits: Japanese is counted by spelling, not by reading; words of another language inside a line are still in; the news and web sources hold some advertising; corrections that depend on the line or on a translation (misread kana, game terms, French verb forms such as *porte*) are not applied, and French is as simplemma gives it.
