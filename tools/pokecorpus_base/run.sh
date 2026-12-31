#!/bin/bash
# Build the PokéCorpus base (step 1 of drafts/proposed-method.md) from a PokéCorpus checkout. See README.md.
# POKECORPUS, POKEAPI_CSV, BASE_BUILD and GC_DIR (config.py) say where the inputs are and where the build goes.
# $1: an earlier build, whose corrected Japanese forms the kana tagger learns from (the second build was given the first one)
set -e
cd "$(dirname "$0")"
python3 read_corpus.py            # every message of every game
python3 name_lists.py             # 1.5 the names of moves, items, abilities and Pokémon as the games' own lists write them
python3 langid.py                 # 1.1 the language of each line; the original
python3 prep_ja.py                # 1.3 the Japanese text counted: kanji reprints, hand respellings, speech in katakana
kanatag/train.sh $1               # 1.3 the kana tagger
for g in $(python3 -c "import config; print(' '.join(config.ORDER))"); do python3 tokenize_game.py "$g"; done
for l in en fr de; do python3 lemmatize.py "$l"; done   # 1.4 dictionary forms, 1.7 spellings
python3 reprints.py               # reprint groups (the counting units of the kana fix)
python3 subject_lines.py          # the lines whose Pokémon, move or item a number or name in the game gives
python3 kinds.py                  # 3 the kind of text of every message
for p in "ja en" "ja fr" "ja de" "ja ko" "en fr" "en de" "fr de"; do python3 align.py $p; done   # 1.1 word alignment
for l in en fr de; do python3 sounds.py "$l"; done      # 2.2 interjections, cries and noises
python3 kana_fix.py               # 1.2-1.3 misread kana, by the evidence of the other languages
python3 ja_fixes.py               # 1.3-1.6 later fixes, compounds, split readings (reads the English cries)
python3 fold_align.py             # 1.1 the links of lines that the file repeats, moved to the first copy
python3 check_kana.py             # the list for the check of 1.3
python3 sounds.py ja              # 2.2 the Japanese interjections, cries and noises
python3 tables.py                 # the tables
