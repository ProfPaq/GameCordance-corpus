#!/bin/bash
# Build the PokéCorpus base (step 1 of drafts/proposed-method.md) from a PokéCorpus checkout. See README.md.
# POKECORPUS, POKEAPI_CSV, BASE_BUILD and GC_DIR (config.py) say where the inputs are and where the build goes.
set -e
cd "$(dirname "$0")"
python3 read_corpus.py            # every message of every game
python3 langid.py                 # 1.1 the language of each line; the original
python3 prep_ja.py                # 1.3 the Japanese text counted: kanji reprints, hand respellings
for g in $(python3 -c "import config; print(' '.join(config.ORDER))"); do python3 tokenize_game.py "$g"; done
for l in en fr de; do python3 lemmatize.py "$l"; done   # 1.4 dictionary forms, 1.7 spellings
python3 reprints.py               # reprint groups (the counting units of the kana fix)
for p in "ja en" "ja fr" "ja de" "ja ko" "en fr" "en de" "fr de"; do python3 align.py $p; done   # 1.1 word alignment
python3 kana_fix.py               # 1.2-1.3 misread kana, by the evidence of the other languages
python3 ja_fixes.py               # 1.3-1.6 later fixes, compounds, split readings
python3 check_kana.py             # the list for the check of 1.3
python3 tables.py                 # the tables
