# Checks

Scripts used to test and read the eleventh to thirteenth builds. Kept as they were run.

- `sample.py`: random sentences with a spelling the neighbour rules decide, for reading.
- `short.py`: short lines for any spelling, equal numbers from the four sources.
- `top1000.py`: the most frequent dictionary forms with the spellings counted under each.
- `capcheck.py`: names and nouns filed under another word, found by their capitals.
- `abbr.py`: abbreviations in capitals that share a spelling with a word (*US*, *AIDS*).
- `two_en.py`, `two_fr.py`, `two_de.py`, `candidates.py`: spellings with two dictionary forms that the eleventh build found; the result is `general_corpus/two_form_candidates.tsv`.
- `agree_games.py`: word forms that count under another word here than in the game text. `same_lines.py`: the same game lines read by both readers. `pairshift.py`: flagged pairs whose words new rules file differently.
- `inv.py`: invisible hyphens and zero-width characters inside words. `newforms.py`: word forms the shared table does not know.
