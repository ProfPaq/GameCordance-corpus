# These rules in the general corpus

**Done (12-28):** the twelfth build (branch `general-corpus`, commit 3fb7b5e) is counted with the rules of cfba02e. The base has corrected these since; `steps35/general_rates.py` files them again, and a later build of the general corpus can take them over:

- French *sucré, sucrée, sucrés, sucrées, sucree* under *sucré* (sweet; were under *sucrer*, to sugar); *rusé, rusée, rusés, rusées* under *rusé* (sly; were under *ruser*); *touchant* under *toucher*.
- German *verdächtigen* under *verdächtig* (suspicious; was a verb of its own); *verbündeten* under *verbündeter* (ally, allied), as *verbündete* and *verbündetes* (its row in `inputs/two_forms.tsv` is gone).

**For the next count: `content_readings.py`** (12-28). Function words that are ordinary words in some lines: *mine* (the pit), *will* (the will to fight), *might*, *being*, *can*, *like* (the verb), *own* (the verb); French *son* (sound), *pas* (step), *être* (a being), *sous* (money); German *Gene*, *Können*, *Nichts*, *mögen* (the verb). `twoforms.py` calls it from `decide()`, so taking over both files is enough. The ordinary word is written with its part of speech (*mine/noun*); the function word keeps its plain form and its mark. Until then `steps35/content_shares.py` estimates the shares from the example sentences.

**The 35 forms of `cons6.py` that are not in the tables** (that chat's point 4: German *dice* under *die*, *port* under *poren*, French *usa* under *user*, English *utilise*, *spade*): no fault in the counts. All of their uses are in lines written in another language: *Si dice* is Italian in the German file, *usa* Italian and Spanish in the French one, *utilise* French in the English one. The token tables have those lines too, but steps 3-5 count a language only by the versions whose status is `own` in `messages.tsv.gz`, and there these forms have no uses. `cons6.py` skips forms that no counted line has.

The rest of this file is the note as it was written for the twelfth build.

(new, 12-27) What the general corpus (branch `general-corpus`, eleventh build, commit 9b50fce) needs to file its words as this base now does. Tried on its 290,000 example sentences.

1. `twoforms.py`, `french_readings.py` and `german_readings.py` in place of its copy of `twoforms.py`, with `inputs/two_forms.tsv`, `readings_fr.tsv`, `participles_fr.tsv` and `word_classes_fr.tsv.gz` (the modules look for them in the folder `inputs/` beside them). Its own rule for *liebe* in `sentence_forms.py` is not reached any more; *weiß* and *krieg* stay as they are there.
2. Four lines of `tools/keyness/sentence_forms.py`, so that the rules know where a sentence begins and ends:

```
in _en, after T = ...:            start = TF.marks('en', s, T)
in _en:                           w = TF.decide('en', T, i, start)       (was: TF.decide('en', T, i))
in _fr, before the second loop:   marks = TF.marks('fr', s, T)
in _fr:                           w = TF.decide('fr', T, i, marks)       (was: TF.decide('fr', T, i))
```

3. The dictionary forms of `inputs/word_forms_{en,fr,de}.tsv` that changed on 12-27 (`cons6.py`, FORMS). Not taken over from the general corpus: English *hms* (under *hm*), *nt* (*not*); French *sales* (*sale*), *mme* and *mlle* (as written: rulebook 5.9a, real-world abbreviations), and *tapie, lamine, cana, magne, massé, pa*, which are other words in the games; German *duck* (*ducken*), *pole* (*pol*), *wimmer* (*wimmern*), *sick* (*sich*), *adams* (*adam*).

Also of use, but not needed for the word forms: in the games *K.O.* counts as *ko*, °C as *celsius*, *Wi-Fi* as *wifi* and *e-mail* as *email* (`signs.py`). The general corpus cuts *K.O.* and °C into letters, so its rates of *ko* and *celsius* are too low for K1.

**The candidates** (`general_corpus/two_form_candidates.tsv`, 272 spellings). 202 of them have rules here, whether their two words mean the same or not: 116 of the 151 that the other chat sorted under "different" or "partly both", and 86 of the 121 it sorted under "same meaning" (French *danse*, German *Kämpfen*). Both sides have to file a spelling alike, or its rate and its count are not of the same word, so the rules go for all 202; step 5 puts words of one meaning together again. No rule here, because the games hardly use the second word or the words beside do not show it: English *ground, arms, spoke, customs, bases, lighter, cooler, slew, axes*; French *communiqué, rentrée, cannes, anime, poussa, pus, pensions*; German *reich, last, leiden, drucken, malen, ausführen, blasen, wilder, gene* and some more.

**Function words.** *mine* is missing from the shared list (`tools/keyness/function_words.tsv`), and so are French *mien* and *tien*.
