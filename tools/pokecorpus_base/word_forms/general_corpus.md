# These rules in the general corpus

(new, 12-27) What the general corpus (branch `general-corpus`, eleventh build, commit 9b50fce) needs to file its words as this base now does. Tried on its 290,000 example sentences.

1. `twoforms.py` and `french_readings.py` in place of its copy of `twoforms.py`, with `inputs/two_forms.tsv`, `readings_fr.tsv`, `participles_fr.tsv` and `word_classes_fr.tsv.gz` (both modules look for them in the folder `inputs/` beside them).
2. Four lines of `tools/keyness/sentence_forms.py`, so that the rules know where a sentence begins and ends:

```
in _en, after T = ...:            start = TF.marks('en', s, T)
in _en:                           w = TF.decide('en', T, i, start)       (was: TF.decide('en', T, i))
in _fr, before the second loop:   marks = TF.marks('fr', s, T)
in _fr:                           w = TF.decide('fr', T, i, marks)       (was: TF.decide('fr', T, i))
```

3. The dictionary forms of `inputs/word_forms_{en,fr,de}.tsv` that changed on 12-27 (`cons6.py`, FORMS). Not taken over from the general corpus: English *hms* (under *hm*), *nt* (*not*); French *sales* (*sale*), *mme* and *mlle* (as written: rulebook 5.9a, real-world abbreviations), and *tapie, lamine, cana, magne, massé, pa*, which are other words in the games; German *duck* (*ducken*), *pole* (*pol*), *wimmer* (*wimmern*), *sick* (*sich*), *adams* (*adam*).

Also of use, but not needed for the word forms: in the games *K.O.* counts as *ko*, °C as *celsius*, *Wi-Fi* as *wifi* and *e-mail* as *email* (`signs.py`). The general corpus cuts *K.O.* and °C into letters, so its rates of *ko* and *celsius* are too low for K1.
