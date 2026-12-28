# Steps 3–5 on all of PokéCorpus

These scripts run steps 3, 4 and 5 of the GameCordance method (`drafts/proposed-method.md` in the project) on the cleaned PokéCorpus of step 1 (the tables of `pokecorpus_base`, branch `pokecorpus-base-data-2`), in Japanese, English, French and German. The user asked for this on 12-26 ("Yes please", to running steps 3–5 on all of PokéCorpus from the base tables). It replaces the trial of 12-25, whose franchise was the Pokédex alone (user, 12-25: "The franchise is the franchise. We have pokécorpus, after all.").

Claude's own decisions are marked **(new)**; readings carried over from the trial are marked **(trial)**.

## Order

| Script | Method | What it does |
|---|---|---|
| `../kinds.py` | 3 (which text counts) | The kind of text of every message, and the story-and-lore flag (rulebook 5.9a). |
| `../sounds.py` | 2.2 | (second run) The interjections, cries and noises, which are no keywords. |
| `general_rates.py` | 3 (K1, L4) | (second run; rewritten 12-28 for the twelfth build) The general corpus's rates of English, French and German words, with what the base has corrected since filed again. |
| `others.py` | 3 (K2, L4) | The other franchises' story and lore text, counted as PokéCorpus is counted. |
| `load.py` | 3–5 | The words each message counts under, its user, and whether it is newly written. |
| `step34.py` | 3, 4 | The runs K1, K2, L3, L4, K3, K4, L2, K5, L1, K6. |
| `mirrors.py` | 5.1, 5.2 | Mirrors and the labels of every use. |
| `rescue.py` | 5.3, 5.4 | Mirror groups and subject groups for the words that fell short; the rare words, tracked apart from their groups. |
| `groupings.py` | 4.2–4.4, 5.3, 5.4 | (added 12-26) The same runs within each kind by other characteristics: item category and pocket, damage class, colour, shape, habitat (user, 12-26: "All of these please."). |

`runs.py` holds the tests and the counts the scripts share. `check35.py` and `check_rare.py` check the results; `report35.py` prints the tables of the research doc.

Run three times on 12-26 on the first build of the base: first as built; then with the comparisons within each kind; then with the rare words tracked apart from rescue and with HOME, Bank and Champions last in the order of "newly written" (below).

**Second build, fourth run (12-26 and 12-27).** The user, on the count of rare words of those runs: "That seems suspicious, though. That could be a case of minor variations of the same word not being grouped that arguably should be, similar to words of the same lemma being counted separately". The base was corrected (`../README.md`, "Words written in more than one way"), and steps 3–5 were run again on it, with the general corpus filed under the same dictionary forms and the sounds set aside. **Fifth run (12-27, evening):** the base with spellings of two words decided by the line, abbreviations with full stops, °C and printed sounds put right (`../README.md`), and the eleventh build of the general corpus. **Sixth run (12-28):** every word form looked up, two-word spellings in French and German redone. **Seventh run (12-28):** the twelfth build of the general corpus, counted with the base's own rules, so that its rates are no longer estimates; the map of dictionary forms corrected (it had *gone* under *gan*, so that the general corpus's and the other franchises' *gone* did not count under *go*); French *sucrée, sucrés* under *sucré* and *rusés* under *rusé*, German *verdächtigen* under *verdächtig*, *verbündeten* under *verbündeter*. `order.sh` runs everything in order. `check_rare.py` counts from the token tables, so `../tables.py` has to run before it.

## Which text counts

- **Story and lore** (rulebook 5.9a, 12-08: "Dialogue, voice lines, lore, Pokédex and item descriptions; leave out menus, settings, battle and system messages, stat text"). PokéCorpus has no labels for this, so `kinds.py` makes them **(new)** (UNITE has no story text; some files of Sleep, TCG Pocket and the Stadium games were sorted by reading them, `../inputs/kinds_by_hand.tsv`): Pokédex, item, description, dialogue count; names lists, system, battle, move and ability descriptions do not. Move descriptions are a kind of text of their own: like Pokédex entries, they are compared by type only within their own kind (rulebook 5.9a, 12-26), and in step 4.2 (K4) each kind is compared with the other kinds.
- **Own versions only:** a message counts in a language when its version in that language is written in that language (`langid.py`).
- **Reprints count once** (method, "Choosing the corpus" 3; "Members big enough to judge"). Per language, in release order, a message is not newly written when its words are the same sequence as an earlier message's, or when it is in the reprint group of an earlier message (`reprints.py`) and their sets of words overlap by 80 % of the larger set or more. It belongs to the game that first wrote it. HOME, Bank and Champions come last in the order **(new, corrected 12-26)**: they collect other games' texts, and their files are updated with each later game, so at their own release dates they took the Pokédex entries, item and move descriptions of Omega Ruby and Alpha Sapphire, Sun and Moon, Legends: Arceus, Scarlet and Violet, Legends: Z-A and others. A retranslated reprint counts as newly written in the language that retranslated it **(new)**.
- **Names:** the names joined in step 1 (Pokémon, moves, items, abilities, places, natures, types: PokeAPI's lists) are left out of the runs, as in the trial. Character names, region names and other names not in those lists are counted as words.

## Users and units (new)

The rulebook's general key rule asks for 2 speakers. PokéCorpus has no speaker labels, so: a Pokédex entry's user is its evolution line; a move description's, the move; an item description's, the item (PokeAPI's item flavor texts, matched as `kinds.py` matches them), else its reprint group; a description's, its reprint group; a dialogue line's, its text unit (game, file and message ID without its last part: one map, script or message file). The same units serve step 5.1.

## The other franchises (K2, L4)

The corpus repository's other games (branch `main`, `corpus/`), as franchises: Dark Souls (1, III), Elden Ring, Final Fantasy XIV, The Legend of Zelda (Tears of the Kingdom), Warcraft, Harvest Moon (Friends of Mineral Town), Kingdom Hearts (II Final Mix), Fields of Mistria, Total War: Warhammer (I–III). Their story and lore files were chosen by Claude from the file names and a reading of sample lines **(new)**; the list is in `others.py`. They are counted with the same tokenizer, dictionary forms (the base's; `forms.py` with their own counts for a word form the base lacks), word forms of two words by the words beside them (`../twoforms.py`, without translations), spellings and compounds; the kana fix needs aligned translations and is not applied to them. A text repeated word for word within a franchise counts once.

Languages: Japanese has Dark Souls, Elden Ring, Final Fantasy XIV, Harvest Moon and Zelda; English all nine; French Fields of Mistria, Final Fantasy XIV, Kingdom Hearts and Warcraft; German Final Fantasy XIV, Harvest Moon, Kingdom Hearts and Warcraft. The set is small and mixed in genre, so the label "shared by all games" is weak (method, step 3).

## The runs

As `runs.py` states. In short: the general key rule (G² ≥ 15.13, Log Ratio ≥ 1, 2 uses by 2 users) for K1–K4 and K6; the type keyness test for K5 (3 units, rate ratio 2 or more, chance under 1 in 1,000); lockword conditions 1–3 for L2–L4, 1–2 for L1; K1 against 40 million words of the general corpus **(trial)**; condition 3 as every member's 95 % interval inside Log Ratio ±0.5 **(trial)**; Japanese general rows summed over parts of speech **(trial)**.

- **L3 and K3:** the games of `tools/keyness/pokemon_reference.json` (rulebook 5.9a: installment pages): HOME, Bank and Champions left out as members; each game's K3 reference leaves out the game's family.
- **K4:** each kind of text against the other kinds counted (Pokédex, item, description, dialogue, move) in the games that have that kind.
- **L2, K5, L1, K6:** Pokédex entries and move descriptions, which have types (`inputs/dex_move_types.tsv`, from the type keyness work: newest type, Mega forms' types). Items, descriptions and dialogue have no types yet.

**What is set aside as no keyword** (method, step 2.2; `runs.content`), at one place for all steps: function words as the general corpus's lists have them, one mark per spelling (`tools/keyness/function_words.tsv`, branch `general-corpus`, read by hand there), with a few Japanese words that carry a meaning taken out (`../inputs/ja_content_words.tsv`); interjections, cries and noises, and a word where it stands alone as a sound (`*sigh*`; `../signs.py`, `../sounds.py`; rulebook 5.9a, 12-08: "Interjections and other onomatopoeia are not keywords"); single letters; numbers; names of step 1.

**The general corpus's rates (new, second build; rewritten 12-28).** Since its twelfth build (branch `general-corpus`, commit 3fb7b5e) the general corpus files its words by the base's dictionary forms and decides spellings of two words with the base's own rules, sentence by sentence. `general_rates.py` takes its rates over as they are, with two additions. Word forms that the base has corrected since (`SINCE` in the script) are filed again, exactly and per source. And seven spellings that the base decides by the English line (*nouvelles*: news, or new; *élevé* and its forms; *copieuse*; German *geschickt*) are divided in the games' own shares, which is an estimate. Forms that the general corpus files differently on purpose (its `forms_differing_from_games.tsv`: *att*, *chang*, *adams*) stay as they are there. Function words are the general corpus's own lists, read by hand (`tools/keyness/function_words.tsv` on its branch). Japanese needs none of this: both sides use UniDic's dictionary forms. The general corpus's Japanese text is written with kanji as a rule, so the kana tagger is not applied to it.

## Step 5

- **Mirrors** (5.1): over the newly written Japanese originals and their own translations; both routes, the second through the links between the translations (`en-fr`, `en-de`, `fr-de`). Forward and back shares are taken over the units where each word occurs **(new: the trial took the translated word's units from its links)**.
- **Rescue** (5.3): every word that fell short (rare in step 3; "cannot tell" in K3 per game, in K4 or L2 per kind, in K5 per type), in any language. Groups joined as in the trial **(trial)**. A group is rescued where it passes in a language where one of its words fell short, and the pass is recorded for the group as one meaning. A group counts once per level, context and language, by the words it counts. Where the reference has no links (general corpus, other franchises), a partial member's reference count is scaled by its share of uses linked to the group **(new)**.
- **Rare words** (5.3.4–5, for step 6; user, 12-26: "The point of rare words is to detect them as words that are associated with something specific in a kind, an installment or a franchise. So if we rescue them, do we lose a way of tracking their rarity?"): every word a keyword run could not judge keeps its label, whether a group of it passes or not, with its uses, its places and its common group-mates. A word whose uses are all in one installment (a game with its remakes and sister versions) and that is not key there is "cannot tell" in K3, so it is rare in that installment (method, step 4.1; user, 12-27: "Yes to all."). An L2 "cannot tell" alone does not make a word rare **(new)**: K4 could judge it. A common group-mate of a Japanese word is another word of its group; of a translated word, another candidate of the same Japanese word (method, step 10); neither is rare at that level.
- **Subject groups** (5.4): the lexicographer files of Open English WordNet 2024, through the Interlingual Index for the other languages **(trial)**.

## Outputs

`<BUILD>/steps35/`: `step3_<lang>.tsv` (every word: counts, K1, K2, L3, L4, pile, nominated, label), `step41_<lang>.tsv` (key words per game), `step42_<lang>.tsv` (K4 key or L2 locked words per kind), `step43_<lang>.tsv` (the types' words), `step44_<lang>.tsv` (members' key and avoided words), `words_<lang>.tsv`, `mirrors_<lang>.tsv`, `places_<lang>.tsv.gz` (every labelled use), `rescued.tsv.gz` (the mirror groups that pass, with their words that pass alone and their rare words), `subjects.tsv`, `rare_words_<lang>.tsv.gz` (one row per rare word: its uses and places in the whole franchise), `fell_short_<lang>.tsv.gz` (one row per word, level and context where it fell short), `groupings*` (the same for the other characteristics), and the summaries `steps34.json`, `step51-52.json`, `step53-54.json`.
