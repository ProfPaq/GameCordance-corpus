# How the word-form tables were made

**(new, 12-26)** `inputs/word_forms_<lang>.tsv` lists every word form of PokéCorpus whose dictionary form `tools/keyness/forms.py` gets wrong or leaves inflected (English 755, French 5,005, German 11,721). `wordforms.py` puts the table before forms.py. `inputs/spelling_variants.tsv` holds the misspellings, dialect spellings, fused words and fragments, `inputs/fr_verb_forms.tsv` the verbs of French verb + pronoun words.

These are the scripts that built them, as they were run (their paths point to the scratch folder of the run). They are kept to show the rules; the tables are the result, and the base reads only the tables.

| Script | What it does |
|---|---|
| `lex.py` | The word lists: spaCy lookups data (lemma lists of all three languages), wordfreq, the general corpus's tables. |
| `vocab.py`, `story_vocab.py` | Every word form of the base with its uses and its share of capitals; the same for the counted text only. |
| `en2.py`, `fr2.py`, `de2.py` | First layer: the dictionary form each word list gives, next to forms.py's; the disagreements were read. German also HanTa's analyses, checked against the word lists because HanTa invents forms; French Lefff 3.4. |
| `en3.py`, `en4.py` | English: corrections read by hand; then all *-ing* forms under their verb but for the nouns and adjectives listed there, British and American spelling as one word (breame), comparatives, irregular forms. |
| `fr3.py`, `fr3_run.py`, `fr_ctx.py`, `fr_view.py` | French: a form that belongs to a noun and a verb (*baisse, arrivée*) goes where the games' text uses it more, by the word before it; participles; accents. |
| `de3.py`, `de3_run.py`, `de_accent.py` | German: participles under the verb unless they are adjectives of their own; compounds by their last part; spellings with French accents (*abär*). |
| `typo.py` | Word forms one letter away from a much more common word: candidates for `spelling_variants.tsv`, all read. |
| `de5.py` | German, run after `assemble2.py`: 315 corrections found by reading the rare words of the second build (*Pokémon-Kämpfen* under *Pokémon-Kampf*, plurals of compounds, inflected adjectives, *untere/hintere*, ß and ss). It writes them into `word_forms_de.tsv`. |
| `cons6.py` | Run after `de5.py`, on a built base: one word, one dictionary form. For every stem it was listed which inflected forms went to different words, and which dictionary forms were themselves an inflected form of another one or no word at all; all lists were read. *bunte* went apart from *bunt*, *spéciale* from *spécial*, *shelves* from *shelf*; German *sicher* (sure, 3,329 uses) had been filed under *sich*. A German participle and its inflected forms go to one word, the verb, unless they are listed as an adjective or noun of their own (*vergangen*, *geliebt*, *Angestellter*). English *-ward/-wards*, *among/amongst*, *while/whilst*, *disc/disk* and *localization/localisation* are one word each. Nouns and adjectives of one spelling stay apart (*Tiefe*, *tief*). (12-27) German separable verbs whose infinitive the texts do not have go to it all the same (*hierhergezogen* to *hierherziehen*, *dabeihat* to *dabeihaben*, *rumzuhocken* to *rumhocken*); French names that the old games print in capitals without accents go with the accented form (*CELADOPOLE*, *Céladopole*); hyphenated French words that are one word keep their own form (*vice-versa*, *va-et-vient*). |
| `readings_fr.py` | (12-27) French, run on a finished base: writes `inputs/readings_fr.tsv` (spellings that are a verb form and a noun or an adjective: dictionary form per reading, usual reading, whether both occur) and `inputs/word_classes_fr.tsv.gz` (what each French word can be, from Lefff 3.4; Sagot 2010, LGPL-LR: `french_lefff_lemmatizer/data/lefff-3.4.mlex` in the GitHub repository ClaudeCoulombe/FrenchLefffLemmatizer, md5 42cf1dccc75668c7ac51408d259f57f4; the pip package does not hold it). `inputs/participles_fr.tsv` holds the participles that `two_forms.py` had found. |
| `ja_kana.py` | Japanese, run on a built base: writes `inputs/word_forms_ja.tsv`, words in kana that the base counts in another spelling (HAND, read one by one with the English word linked to them) and drawn-out words (LONG, by rule, read). |
| `ja_misread.py` | Writes `inputs/ja_misread.tsv`: rare words that are misreadings of kana, line by line. `inputs/ja_misread_words.tsv` was typed in by hand after the same kind of reading. |
| `variants_list.py` | Writes `spelling_variants.tsv` (the list itself, with the kind of each entry). |
| `fr_verbs.py` | Writes `fr_verb_forms.tsv`. |
| `assemble2.py` | Writes `word_forms_<lang>.tsv`: only word forms that PokéCorpus has, and only where the result differs from forms.py's. |

Rules behind the tables: rulebook 5.9a (12-09: "Absolutely and this goes for all words with a root word."; derived words stay separate; misspellings, dialect and drawn-out words under the standard spelling).
