"""Pokémon-only corrections of English, French and German dictionary forms, copied verbatim from the type keyness
builders (branch type-keyness-builders, tools/type_keyness/): rebuild5.py (FIX5, REMAP_L, the extras it passes to
forms.py), defix.py (POST), lemmatize_freq.py (NAMES). forms.py (tools/keyness, commit 8fbabab) does the rest.
FIX5: lemma fixes found in the rebuild-5 lists (12-20/22): stems, participles, abbreviations; None drops the word.
REMAP_L: one spelling, two words; the English line (or the line itself) decides."""
import csv, os
FIX5_ALL = {'en': {'atk': 'attack', 'gan': 'go', 'st': None, 'nd': None, 'rd': None, 'thinke': 'think', 'springe': 'spring', 'spcl': 'special', 'def': 'defense', 'sp': 'special', 'f': 'fahrenheit',
               'ski': 'sky', 'rug': 'rugged'},
        'fr': {'porte': 'porter', 'rate': 'rater', 'fine': 'fin', 'monte': 'monter', 'déclenche': 'déclencher', 'asperge': 'asperger', 'coule': 'couler', 'conserve': 'conserver',
               'avalant': 'avaler', 'atq': 'attaque', 'er': None, 'e': None, 'ème': None, 'nd': None, 'donne': 'donner', 'tenu': 'tenir', 'relève': 'relever', 'touchant': 'toucher', 'spéciale': 'spécial', 'spé': 'spécial',
               'spe': 'spécial', 'def': 'défense', 'déf': 'défense', 'v': 'volt', 'consume': 'consumer', 'généré': 'générer',
               'erre': 'errer', 'plane': 'planer', 'tenebres': 'ténèbres', 'fifre': 'sous-fifre', 'electrik': 'électrik',
               'régénéré': 'régénérer', 'ruser': 'rusé', 'orne': 'orner', 'sucrer': 'sucré'},
        'de': {'spez-ver': 'spezial-verteidigung〈term〉', 'spez-vert': 'spezial-verteidigung〈term〉', 'sp-vert': 'spezial-verteidigung〈term〉',
               'spez-ang': 'spezial-angriff〈term〉', 'spez-angr': 'spezial-angriff〈term〉', 'sp-ang': 'spezial-angriff〈term〉', 'alolas': 'alola', 'hisuis': 'hisui', 'galars': 'galar', 'paldeas': 'paldea', 'kantos': 'kanto', 'johtos': 'johto',
               'hoenns': 'hoenn', 'sinnohs': 'sinnoh', 'einalls': 'einall', 'kalos’': 'kalos', 'angr': 'angriff', 'riech': 'riechen', 'reib': 'reiben', 'beiß': 'beißen', 'liebst': 'lieben', 'weißer': 'weiß',
               'verlorene': 'verloren', 'legendäre': 'legendär', 'mögliche': 'möglich', 'telekinetischer': 'telekinetisch', 'damien': 'damit', 'rank': 'ranke', 'ang': 'angriff', 'geg': 'gegner', 'gegn': 'gegner', 'evtl': 'eventuell',
               'anw': 'anwender', 'iger': None, 'd': None, 'glaub': 'glauben', 'lach': 'lachen', 'trink': 'trinken', 'getroffene': 'treffen', 'getroffen': 'treffen',
               'zugefügt': 'zufügen', 'sp': 'spezial', 'spez': 'spezial', 'vert': 'verteidigung', 'ver': 'verteidigung', 'v': 'volt',
               'wettereffekten': 'wettereffekt', 'statusprobleme': 'statusproblem', 'photosynthese': 'fotosynthese',
               'mio': 'million', 'zerschmettert': 'zerschmettern', 'drachen': 'drache', 'raub': 'rauben'},
        'ja': {}}
REMAP_L_ALL = {'fr': {'fils': ('fil', 'en', r'thread|silk|string|web|wire|filament'), 'gelée': ('gelé', 'en', r'froz|freez|frost|\bice|icy')},
           'de': {'schwamm': ('schwimmen', 'en', r'swam|swim'), 'belieben': ('beliebt', 'en', r'popular|loved|favou?rite|well.liked|beloved|adored|prized'),
                  'mann': ('man', 'de', r'Mann(?:\s|\\[nrc])+kann')}}
# (12-27: 'o' and 'k' under 'k.o.' taken out of REMAP_L; each K.O. counted twice that way. signs.py joins the two letters.)
EXTRA_SURFACE = {'en': {'leaves': 'leaf', 'minigears': 'minigear'}}
POST={'putz':'putzen','millionen':'million','lichen':'licht','polle':'pollen','trope':'tropen','fossilie':'fossil','außenden':'aussenden','funk':'funke',
 'sing':'singen','gleit':'gleiten','schwarzer':'schwarz','hochgiftige':'hochgiftig','psychokinetische':'psychokinetisch',
 'vulkanischen':'vulkanisch','elektromagnetischen':'elektromagnetisch','schneereichen':'schneereich','winde':'wind',
 'löffeln':'löffel','giftsporen':'giftspore','psykräfte':'psykraft','wassersalven':'wassersalve','wassergeschosse':'wassergeschoss','arme':'arm'}
NAMES = {l: set() for l in ('en', 'fr', 'de')}
for r in csv.DictReader(open(os.path.join(os.environ.get('POKEAPI_CSV', '/home/claude/pokeapi/data/v2/csv'), 'pokemon_species_names.csv'), encoding='utf-8')):
    l = {'9': 'en', '5': 'fr', '6': 'de'}.get(r['local_language_id'])
    if l: NAMES[l].add(r['name'].lower())

# ---- Scope of FIX5 over the whole corpus (added 12-25 for the PokéCorpus base). FIX5 was made from the Pokédex and
# move lists of rebuild 5, so it applies as it stands to Pokédex entries and move descriptions only (as validated),
# except that two entries keep to the word forms they were made for there (skies, rugged).
# Elsewhere only the entries below apply, after a reading of every FIX5 and REMAP_L entry's hits outside those lines
# (fix5_audit): stat abbreviations, region genitives, inflected forms the lemmatizer leaves, and lemmatizer artefacts.
# DIGIT: fragments of ordinals and units, applied only to a token that stands right after a digit (or after ° for
# Fahrenheit, after % for German -iger): 1st, 2e, 10°F, 10%iger. Not applied outside Pokédex entries and move
# descriptions (the same spelling is another word there): en ski (ski slopes), rug (Pokopia rugs), fs; fr porte and
# portes (door), tenue (outfit), conserve, rate, plane, damien; de d (letters, initials), vs (versus), rank (English
# "rank"), ränke (intrigues), raub (the noun, robbery).
FIX5_ONLY_FROM = {('en', 'ski'): {'skies'}, ('en', 'rug'): {'rugged'}}
DIGIT = {'en': {'st': None, 'nd': None, 'rd': None, 'f': 'fahrenheit'},
         'fr': {'e': None, 'er': None, 'ème': None, 'nd': None, 'v': 'volt'},
         'de': {'v': 'volt', 'iger': None}}
GENERAL = {
    'en': {'atk': 'attack', 'gan': 'go', 'thinke': 'think', 'springe': 'spring', 'spcl': 'special', 'def': 'defense',
           'sp': 'special'},
    'fr': {'spéciale': 'spécial', 'spé': 'spécial', 'spe': 'spécial', 'def': 'défense', 'déf': 'défense', 'atq': 'attaque',
           'electrik': 'électrik', 'tenebres': 'ténèbres', 'fifre': 'sous-fifre', 'fine': 'fin', 'généré': 'générer',
           'régénéré': 'régénérer', 'avalant': 'avaler', 'touchant': 'toucher', 'déclenche': 'déclencher',
           'asperge': 'asperger', 'coule': 'couler', 'relève': 'relever', 'erre': 'errer', 'orne': 'orner',
           'monte': 'monter', 'consume': 'consumer', 'tenu': 'tenir', 'donne': 'donner', 'sucrer': 'sucré', 'ruser': 'rusé'},
    'de': {k: v for k, v in FIX5_ALL['de'].items() if k not in ('d', 'v', 'iger', 'rank', 'raub', 'damien')},
}
# GENERAL entries that keep to some word forms outside Pokédex entries and move descriptions
GENERAL_NOT_FROM = {('fr', 'donne'): {'donnees'}, ('fr', 'sucrer'): {'sucrer'}, ('fr', 'ruser'): {'ruses'}}
GENERAL_ONLY_FROM = {('de', 'rank'): {'ranken', 'ranke'}}
