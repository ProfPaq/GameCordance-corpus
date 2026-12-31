#!/bin/bash
# Steps 3-5 on the base (../run.sh first), in order. Every script reads <BUILD>, writes <BUILD>/steps35 and may be run again alone.
set -e
cd "$(dirname "$0")"
rm -f "${BASE_BUILD:?}/steps35/steps34.json"
python3 general_rates.py          # the general corpus under the base's dictionary forms
python3 others.py                 # the other franchises' text, counted as the base counts
python3 load.py                   # the counted words, users, newly written messages
python3 check_species.py          # is every Pokédex entry under the right Pokémon? stops with an error when one is not
python3 check_subjects.py         # the same for move and item descriptions, and for the kinds of text of files whose name says it
for l in ja en fr de; do python3 step34.py $l; done    # steps 3 and 4
python3 mirrors.py                # 5.1, 5.2
python3 rescue.py                 # 5.3, 5.4 and the rare words
python3 groupings.py              # the comparisons within each kind by other characteristics
python3 entry_tags.py             # the tags of every Pokédex entry; the words of each tag with their entries
python3 check35.py; python3 check_rare.py; python3 report35.py
# trials (12-30), each on its own: trial_mineral.py [nopsychic], trial_stages.py [variants | single], trial_stages_checks.py, trial_stages_meanings.py; their workbooks last
