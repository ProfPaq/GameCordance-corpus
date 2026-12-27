# The kana tagger

**(new, 12-26)** It reads the words of Japanese text that is written in kana. The user, 12-26, on the number of rare words: "That could be a case of minor variations of the same word not being grouped that arguably should be, similar to words of the same lemma being counted separately". In Japanese the largest cause was the tokenizer. UniDic lists most words with their kanji spelling only: *saikyō* (最強, strongest) written さいきょう is not in it, so the line is cut into *sai* (際) and *kyō* (今日). The games up to HeartGold and SoulSilver are written in kana throughout, and the later ones write many words in kana.

## How it works

1. **Dictionary** (`make_dict.py`): UniDic, plus the kana spelling of every word it lists with kanji. Costs are UniDic's own, moved towards the games' words by how much more often they use a word than the general corpus does. Rough speech it lacks is added (*tsuē* つえー, *yabē* やべー).
2. **Training lines** (`make_gold.py`): from *Black* and *White* to *Legends: Arceus* the games hold every line twice, in kana and with kanji. The kanji version shows how the kana version is to be read: 93,514 lines with 1.45 million words. A word that stands in kana in both versions is taught only where other lines or the translations confirm the tokenizer's reading of it; around the long mark of drawn-out speech nothing is taught.
3. **Training** (`kanatag.cpp`): a lattice of all dictionary words that fit the line, UniDic's connection costs, and weights for words, pairs of neighbouring words and spaces (the games put spaces between phrases), learned with an averaged structured perceptron. 4,000 lines are kept for the test.
4. **Use** (`ktag.py`, called by `toklib.toks_ja`): a word written with kanji stays as the standard tokenizer reads it, and so do the official names; the kana between them is read by the kana tagger, with those words as its context.

Drawn-out speech counts under the word it draws out (rulebook 5.9a, 12-08): しまーす (*shimāsu*) is します, すっごーい (*suggōi*) 凄い, おはよー (*ohayō*) 御早う. The lattice looks such a stretch up without the long mark, or with the vowel the mark stands for. No word ends inside a syllable such as ひょ (*hyo*). A run of kana that no words fit stays whole, as written; mostly these are cries.

## Test

3,852 lines that the training never saw. A word counts as right when it covers the same letters and gets the same dictionary form as in the version with kanji:

| Reader | Words right | Lines without a mistake |
|---|---|---|
| Standard tokenizer | 91.1 % | 35.5 % |
| Kana tagger, dictionary only (first 1,000 lines) | 93.1 % | 51.9 % |
| Kana tagger, trained | 98.4 % | 84.6 % |

The share of the standard tokenizer looks high because particles and endings make up most words. Of the words that the other version writes with kanji it got about three in ten wrong.

What is left is mostly homophones that kana cannot tell apart (*machi*, 町 or 街; *kane*, 金 or 鐘). `kana_fix.py` settles those by the translations.

A second check read the 40,053 lines that a game gives once in kana and once with kanji, both through the finished build. It gave 119 more words for `cut_words.txt` (*idenshi*, 遺伝子, gene; *ibasho*, 居場所) and 59 pairs of homophones for `gloss_words.tsv`. A pair was taken only where the English word points to the right one in at least 85 % of the lines the tagger had wrong; もの (*mono*, 物 thing, 者 person) with *who* was right in 52 % of them and was left out.

## Tables (`tables/`)

| File | What it holds |
|---|---|
| `cut_words.txt` | Words that the tokenizer cuts in two where they stand in kana in both versions of a line (*kinomi*, 木の実; *hadō*, 波動), found by comparing every run of kana words that spells a JMdict word with the English line. |
| `gloss_words.tsv` | Homophones the English line tells apart (*okō*: 置く, to put, or 御香, incense). |
| `other_kata.txt` | Wrong readings and what they should be; `=`: as written (a name); `?`: open. |
| `legit_kata.txt` | Words with kanji that the games write in katakana. |
| `ja_agree.tsv` | Whether the translations agree with the dictionary form of a katakana word. |
| `kata_words.txt` | Katakana that always stands for the word with kanji (コレ, 此れ). |
| `more_words.txt` | Words that UniDic has only in parts, and spoken forms it lacks. |

`train.sh` builds everything into `<BUILD>/kanatag` (about 15 minutes on one core).
