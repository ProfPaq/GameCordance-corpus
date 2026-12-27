#!/bin/bash
# Builds the kana tagger in <BUILD>/kanatag (about 15 minutes on one core). $1: an earlier build, whose corrected forms
# the training lines take over (make_gold.py); without it the tokenizer's own forms
set -e
cd "$(dirname "$0")"
OUT=${BASE_BUILD:?}/kanatag; MAT=$(python3 -c "import unidic_lite; print(unidic_lite.DICDIR)")/matrix.bin
mkdir -p "$OUT"
g++ -O3 -march=native -DLIB -shared -fPIC -o "$OUT/libkanatag.so" kanatag.cpp
g++ -O3 -march=native -o "$OUT/kanatag" kanatag.cpp
python3 make_gold.py $1
python3 make_dict.py
"$OUT/kanatag" "$OUT/dict.tsv" "$MAT" "$OUT/train.txt" "$OUT/test.txt" 4 0.5 "$OUT/weights.bin"
