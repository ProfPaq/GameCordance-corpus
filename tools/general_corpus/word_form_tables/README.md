# How the shared dictionary-form tables were made

The scripts that wrote `tools/keyness/word_forms_en.tsv`, `word_forms_fr.tsv`, `word_forms_de.tsv`, `fr_verb_forms.tsv` and `function_words.tsv` (27 December 2026). They are kept as they were run: paths point to the workspace they ran in.

For every word form of the general corpus and of the game text, in this order:

1. `hand/<language>.txt`: read by hand. `form=dictionary form`; a word alone stays as it is written.
2. The form the game text gives it (`cover.py`: the usual form in the tables of branch `pokecorpus-base`).
3. The rules of that branch, run on the general corpus's own counts (`dec_en.py`, `dec_fr.py`, `dec_de.py`).
4. Old spellings under today's (`oldde.py`, `old_fr` in `mkform.py`); drawn-out words under the plain word; names whose ending the lemmatizer cuts off left as written (`guard_de.py`).

`mkform.py` puts the four together, `write_table.py` writes the tables. `func_lists.py` and `ja_marks.py` hold the function-word lists.

Steps 2 and 3 need branch `pokecorpus-base` beside this one. Word lists used to check a form: simplemma 2.0.0, HanTa 1.2.1, lemminflect, breame, spaCy's lookup tables, Lefff 3.4 (LGPL-LR), UniMorph (CC BY-SA). None of them is copied here.
