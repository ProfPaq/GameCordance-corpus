"""Function words that are ordinary words in some lines (step 1.4); (new, 12-28).

The list of function words has one mark per spelling, so everything written like one was set aside: Oreburgh Mine with "a friend of mine",
the will to survive with "it will rain", le son d'une flûte (a sound) with son sac (his bag), Gene with gen. The user, 12-28, on "mine now counts as a
pronoun everywhere, so the coal mine is no longer a keyword for Diamond/Pearl": "Yeah that isn't acceptable." Rulebook 5.9a (12-28): "A spelling
that is a form of two words counts under the word it is in that line".

decide(lang, toks, i, start, lines) gives the ordinary word, written with its part of speech (mine/noun, like/verb), or None: the function word, which
keeps its plain form. ALWAYS: word forms that only the ordinary word has (mines, owned, êtres, Gene). The others go by the words beside them;
where the line is a message of PokéCorpus, its other versions decide the doubtful cases (EVID). Not told apart: the auxiliaries (have, do, faire,
haben) as verbs of their own, and adverbs or prepositions used as nouns (the inside, le dessus)."""
import re
def _s(x): return frozenset(x.split())
def _t(x): return dict(y.split('>') for y in x.split())
ALWAYS = {
    'en': _t('mines>mine/noun mined>mine/noun mining>mine/noun beings>being/noun cans>can/noun liked>like/verb liking>like/verb owns>own/verb owned>own/verb '
             'owning>own/verb pleased>please/verb pleases>please/verb pleasing>please/verb insides>inside/noun tilled>till/verb tilling>till/verb '
             'nearing>near/verb nears>near/verb neared>near/verb willed>will/noun wills>will/noun downing>down/verb downed>down/verb '
             'kinder>kind/adjective kindest>kind/adjective prettier>pretty/adjective prettiest>pretty/adjective'),
    'fr': _t('sons>son/noun êtres>être/noun'),
    'de': _t('sondert>sondern/verb')}
CAP = {'de': _t('gene>gen/noun genen>gen/noun gens>gen/noun gegenübers>gegenüber/noun paare>paar/noun paaren>paar/noun paares>paar/noun')}      # with a capital
POSS = _s('my your his her its our their'); NOTNOUN = _s('be have not now get go also never always become receive take start learn gain soon then only just still likely probably surely definitely certainly make come help give do appear continue')
SUBJ = _s('i you we they who')
HUMAN = _s('human living alien single every each supernatural divine higher mysterious inanimate sentient intelligent spiritual superior celestial legendary mythical another conscious rational mortal individual supreme')
EVID = {('en', 'mine'): (r'\bMinen?\b|-Mine|Bergwerk|Bergbau|Stollen|Kohle|Minen', r'\bmines?\b|carrière', r'炭鉱|炭坑|鉱山|こうざん|たんこう|タンコウ|こうざん'),
        ('en', 'will'): (r'\bWillen?s?\b|[Ww]illens', r'volonté|\bgré\b|détermination', r'意志|意思|いし|気持ち|根性'),
        ('en', 'might'): (r'Kraft|Kräfte|Macht|Stärke|kräft|mächt', r'\bforces?\b|puissan', r'力|ちから|パワー|全力'),
        ('en', 'being'): (r'Wesen|Geschöpf|Lebewesen|Menschen?\b', r'\bêtres?\b|créature|entité', r'存在|生き物|いきもの|人間|にんげん|神'),
        ('en', 'can'): (r'dosen?\b|Dosen?\b|eimer|kanne|tonne', r'poubelle|canette|arrosoir|\bboîte|conserve', r'缶|カン|かん|ゴミ箱|ゴミばこ|じょうろ|ジョウロ'),
        ('en', 'down'): (r'Daunen|Flaum|Federn', r'duvet|plumes?\b', r'羽毛|うもう|綿毛|わたげ'),
        ('en', 'kind'): (r'\bnett|freundlich|gütig|\blieb|großzügig|liebenswürdig|gutherzig|sanftmütig|Güte', r'gentil|aimable|bonté|généreu|bienveillan|\bsympa', r'優し|やさし|親切|しんせつ'),
        ('en', 'pretty'): (r'hübsch|(?<!ganz )\bschön(?!\s+(?:stark|gut|hart|schwer|viel))|niedlich|\bsüß|\bschick', r'\bjolie?s?\b|\bbeaux?\b|\bbel(?:le)?s?\b|mignon|ravissant', r'奇麗|綺麗|きれい|キレイ|可愛|かわい|カワイ|美し|うつくし|プリティ')}
EVID = {k: tuple(re.compile(x) for x in v) for k, v in EVID.items()}
def votes(raw, lines):
    """how many of the German, French and Japanese versions show the ordinary word; None without versions"""
    t = [lines.get('de'), lines.get('fr'), lines.get('ja') or lines.get('ja-Hrkt')] if lines else []
    return sum(bool(x and rx.search(x)) for rx, x in zip(EVID['en', raw], t)) if any(t) else None
MINE_BEFORE = _s('the coal ore gold silver diamond salt iron copper tin lead uranium nickel zinc jade emerald sulfur sulphur underground abandoned disused deserted old former open pit cast surface land anti galar oreburgh largest every each deep crystal cobalt marble asbestos lignite potash platinum tungsten colliery first new nearby local another gem')
MINE_AFTER = _s('shaft shafts cart carts worker workers entrance entrances badge field fields owner owners site clearance clearing tunnel tunnels explosion collapse disaster manager operator operators production closed closure fire foreman mines rescue')
PRON_BEFORE = _s('of like than as is s are re was were be been isn not both unlike friend friends yours his hers or if')
CAN_BEFORE = _s('trash garbage watering soda empty tin spray beer paint oil gas petrol fuel jerry aluminum aluminium steel soup milk coke cola tuna rubbish')
CAN_AFTER = _s(', of in on and or with from at to into opener openers lid lids is was that which for as by collection collecting recycling').union(('',))      # (12-28, general corpus)
FR_DET = _s('un ce au du quel aucun chaque le')
# (new, 12-29; user: "Split them in that case.") kind: gentle (kind/adjective) or a sort (kind); pretty: beautiful (pretty/adjective) or quite (pretty)
DEG = _s('so very too really how awfully quite pretty most more extremely incredibly always as terribly mighty truly super extra awful real exceptionally especially particularly remarkably unusually rather')
BE = _s('is are was were be been being am m re s isn aren wasn weren seem seems seemed look looks looked sound sounds stay stays remain remains become becomes became act acts feel feels')
KIND_DET = _s('the a an this that these those what which any some every each same other another different all no its their your my his her our certain right wrong only one two three four five first new special rare strange such whatever whichever many several of own particular similar various')
KIND_NOUN = _s('person people man woman lady boy girl trainer trainers pokémon gesture smile heart hearts soul souls nature eyes face offer sir stranger word words folk folks master owner friend friends child children kid fellow gentleman old young professor deed deeds act spirit')
PRETTY_ADV = _s('good much strong cool tough sure well big great hard nice neat amazing awesome impressive bad easy fun rare interesting sweet close far fast quick soon often darn powerful important popular handy useful simple difficult tricky obvious clear lucky busy tired happy exciting weird strange incredible special wild crazy serious small large long old new high low hot cold dangerous scary confident common decent solid similar famous smart clever funny mean harsh intense wicked rad sharp slick swell fine hungry heavy deep dark late early soft rough rude dumb stupid silly bold brave sick mad wide short tall huge tiny keen bright fair damn dang near evenly slim steep sturdy sweet tight tame upset wary')
PRETTY_NOUN = _s('girl girls flower flowers face lady thing things pokémon color colors colour colours dress ribbon ribbons name picture pictures sight shell shells stone stones penny please one ones petal petals and but or in to when with boy little bow scenery view pattern patterns wings feathers voice song garden town place eyes hair smile sure')
def _kind(p2, p, n, n2, lines):
    v = votes('kind', lines)
    if n == 'of': return p in DEG and p != 'pretty' or bool(v and v >= 2 and p in BE and n2 in ('you', 'him', 'her', 'them', 'me', 'us'))
    if n in KIND_NOUN and p not in ('what', 'which', 'same', 'this', 'that', 'these', 'those', 'any', 'every', 'each', 'different'): return True
    if p in KIND_DET: return bool(v and v >= 2) and p in ('a', 'the', 'your', 'my', 'his', 'her', 'their', 'our', 'such', 'that') and n not in ('', 'is', 'are', 'was', 'that', 'which')
    if p in DEG or p in BE or p in ('and', 'but', 'or', 'not', 't', 'both'): return True
    return n in ('and', 'to', 'enough', 'but', 'or', 'hearted') or bool(v)
def _pretty(p2, p, n, n2, lines):
    v = votes('pretty', lines)
    if n in PRETTY_ADV or n in ('darned', 'well', 'much', 'soon'): return False
    if n in PRETTY_NOUN or n == '': return True
    if re.fullmatch(r'[a-z]+(?:ly|ing|ed|ful|ous|ive|able|ible|al|ic|ish|ant|ent|y)', n): return bool(v and v >= 2)
    if p in DEG or p in ('and', 'but', 'or', 'not', 'looking', 'looks', 'look', 'something', 'nothing', 'anything'): return True
    if v is not None: return v >= 1
    return p in ('a', 'the', 'such', 'her', 'his', 'my', 'your', 'their', 'this', 'that', 'some', 'these', 'those', 'many', 'of')
def _en(raw, w, p2, p, n, n2, cap, first, lines):
    if raw == 'kind': return _kind(p2, p, n, n2, lines)
    if raw == 'pretty': return _pretty(p2, p, n, n2, lines)
    if raw == 'mine':
        v = votes(raw, lines)
        if p in ('of', 'like', 'than') and not (v and v >= 2 and n not in ('', 'i')): return False
        if v: return n in MINE_AFTER or p in MINE_BEFORE or p in ('a', 'this', 'that', 'in', 'to', 'our', 'your', 'my', 'and', 's', '') and v >= 1 or cap and not first or v >= 2
        if p in MINE_BEFORE and not (p in ('old', 'first', 'new', 'another') and p2 == 'of'): return True
        if n in MINE_AFTER: return True
        if p in PRON_BEFORE: return False
        if p in ('to', 'll') and n in _s('for the coal gold bitcoin and iron it in data uranium ore out'): return True       # to mine for coal
        return p in ('a', 'this') and n not in ('is', 'and', '') or cap and not first and n not in ('is', 'was', 'too') or p == 'a' or n == 'for' and n2 in ('coal', 'gold', 'ore', 'iron')
    if raw == 'will':
        if n == 'o' or n in NOTNOUN and p != 'free' and not (p == 'own' and n != 'be'): return False       # will-o'-the-wisp is a name
        if p == 'own': return p2 in POSS | {'s', 'one'}
        if p in ('free', 'iron') or p in ('strong', 'good', 'ill', 'political', 'sheer', 'divine', 'popular', 'collective', 'human', 'living', 'last') and n in ('', 'of', 'to', 'and', 'is', 'that', 'or', 'in', 'at'): return True
        v = votes(raw, lines)
        if p in POSS: return v is None or v >= 1 or n in ('', 'to', 'and', 'is', 'easily')
        if p in ('the', 'a', 'no') and n in ('to', 'of', 'and', 'that', 'is', 'was', '', 'or', 'strong', 'which'): return True
        if p == 's' and n in ('', 'to') or n == 'of' and p in ('', 'by', 'with', 's') or p == 'at' and n in ('', 'and', 'by', 'or'): return True
        return bool(v) and (p in ('the', 's', 'of', 'strong', 'with', 'by') and v >= 2 or n == 'yourself')
    if raw == 'might':
        v = votes(raw, lines)
        if p in POSS: return n != 'be' and n not in NOTNOUN
        if v is not None and v == 0: return False
        return p in ('the', 'military', 'economic', 'industrial', 'naval', 'imperial', 'political', 'full', 'terrible', 'physical') and n in ('of', 'and', '', 'to', 'that', 'in', 'is') or n == 'of' or p in ('with', 'of') and n in ('', 'and')
    if raw == 'being':
        if cap and not first and n == 'of': return True                 # (12-28) the dreaded Being of Willpower; also in lines without versions
        if p == 'time' or p in ('for', 'from', 'of', 'by', 'without') and p2 != 'state': return False
        if p in HUMAN or p == 'well': return p != 'human' or n not in ('a', 'the') or p2 in ('a', 'the', 'every', 'no', 'any', 'another')
        v = votes(raw, lines)
        return p in ('a', 'the', 'this', 'that', 'strange', 'powerful', 'great') and (n in _s('of who that which from with whose known called named') and n2 != 'the way' or n == '' or p == 'a') and not v == 0 and not (p == 'that' and n != 'who')
    if raw == 'can':
        v = votes(raw, lines)
        if p in CAN_BEFORE: return p in ('trash', 'garbage', 'watering') or (n in CAN_AFTER if v is None else v >= 1)       # without versions: a beer can in; not steel can save
        return p in ('a', 'the') and (n in ('of', 'opener', 'and', '') and v is None or bool(v)) and n not in ('t', 'not')
    if raw in ('like', 'likes'):
        if raw == 'likes': return not (p == 'the' and n == 'of' or p == 'the' and n in ('', 'which'))
        if p == 'd': return n not in ('', ) or True
        if p in ('would', 'should') or p == 'to' and n not in ('a', 'this', 'that') and p2 not in ('similar', 'close') or p == 'really' or p in ('t', 'not') and p2 in ('don', 'didn', 'doesn', 'do', 'did', 'does', 'wouldn', 'won', 'might', 'would'): return True
        if p in ('you', 'we', 'they', 'i') and p2 in ('would', 'do', 'did', 'if', 'as', 'whatever', 'what', 'that', 'when', 'and', 'but', 'which', 'the', '', 'know', 'think', 'because', 'why', 'where', 'whichever', 'anything', 'pokémon', 'one', 'how', 'much', 'things', 'ones', 'place', 'since', 'so', 'moves', 'type', 'people', 'however', 'whenever', 'something', 'yes', 'though', 'types', 'any', 'anytime', 'wherever'): return not (p2 in ('and', 'that', 'but', '') and n in ('me', 'to')) or n == 'to'
        if p in ('it', 'he', 'she') and p2 in ('would', 'does', 'did', 'didn', 'doesn'): return True
        return p in ('also', 'who', 'might', 'may', 'will', 'just', 'both', 'all', 'still', 'always', 'must', 'll', 'particularly', 'especially') and n in ('to', 'it', 'the', 'them', 'you', 'your', 'my', 'him', 'her', 'their', 'eating', 'playing', 'being') and not (p in ('just', 'all', 'still', 'both', 'especially', 'particularly', 'also') and n != 'to')
    if raw == 'own': return p in SUBJ | {'to', 'already', 'don', 'also', 'll', 'jointly', 'still', 'currently', 'd'} or p == 't' and p2 in ('don', 'didn', 'doesn') or p == 'not' and p2 in ('do', 'did', 'does')
    if raw == 'please': return p in ('to', 'll') and n not in ('', 'come', 'take', 'be') and p2 not in ('used',) or p in ('you', 'i', 'they', 'we') and p2 in ('as', 'whatever', 'if', 'however', 'wherever')
    if raw == 'still': return p in _s('stand stands standing stay stays stood hold sit sits keep keeping holding staying perfectly completely sitting remained kept lie lay') and n not in _s('have has had be in' if p in ('stand', 'stands', 'stood', 'hold', 'stay') else 'have has')
    if raw == 'down':
        if p in ('fluffy', 'feathery', 'eider', 'goose', 'duck', 'downy'): return True
        v = votes(raw, lines)
        return bool(v) and p in ('of', 'soft', 'warm', 'its', 'the', 'white', 'cottony') and (p != 'of' or n not in ('here', 'on')) and v >= 1
    if raw == 'ups': return n in _s('the its your all a their his') and p not in ('grown', 'follow')
    return False
_KIND = {'mine': 'mine/noun', 'will': 'will/noun', 'might': 'might/noun', 'being': 'being/noun', 'can': 'can/noun', 'like': 'like/verb', 'likes': 'like/verb', 'own': 'own/verb',
         'please': 'please/verb', 'still': 'still/adjective', 'down': 'down/noun', 'ups': 'up/verb', 'kind': 'kind/adjective', 'pretty': 'pretty/adjective'}
def _fr(raw, p2, p, n, n2, lines):
    en = ((lines or {}).get('en') or '').lower()
    if raw == 'son':
        if p in _s('un ce au du aucun quel même petit gros drôle étrange beau léger doux bruit') and not (p == 'ce' and n in ('n',)): return True
        return p in ('le', 'chaque', 'l') or p == 'de' and n in ('et', 'ou')
    if raw == 'pas':
        if n != 'mûres' and p in ('un', 'chaque', 'ses', 'mes', 'tes', 'nos', 'vos', 'leurs', 'premier', 'faux', 'quelques', 'grand', 'grands', 'petit', 'petits', 'du', 'au', 'ces', 'mon', 'son', 'le', 'des', 'cent', 'mille'): return not (p == 'du' and n == 'tout') and not (p == 'un' and n in ('du',))
        return p in ('deux', 'trois', 'quatre', 'dix') and n in ('de', 'd', 'en', 'du', '', 'vers', 'et') or p == 'les' and n in ('de', 'du', '', 'des', 'dans')
    if raw == 'être':
        if n in ('humain', 'vivant', 'suprême', 'originel', 'aimé', 'cher', 'humains') and p in ('l', 'un', 'cet', 'd', 'chaque', 'tout', 'aucun', 'quel', 'seul', 'autre', 'premier', 'comme', 'bel') and not (p == 'd' and not en and n == 'aimé'): return True
        return p in ('un', 'cet', 'chaque', 'quel', 'aucun', 'bien-être', 'petit', 'étrange', 'mon', 'son', 'ton') and p2 not in ('l',)
    if raw == 'ton': return p in ('un', 'ce', 'du', 'même', 'le', 'bon') and not (p in ('ce', 'le') and n and n[:1].isupper())
    if raw == 'vers': return p in ('des', 'ces', 'quelques', 'ses', 'mes', 'tes', 'premiers') or p in ('les', 'deux', 'en') and n in ('de', '', 'du', 'et', 'libres', 'qui', 'sont')
    if raw == 'sous': return p in ('des', 'mes', 'tes', 'ses', 'nos', 'vos', 'leurs', 'gros', 'ces') or p in ('de', 'd') and p2 in ('assez', 'plus', 'pas', 'beaucoup', 'trop', 'peu', 'tas', 'max') or p == 'les' and n in ('', 'de', 'et', 'pour', 'qui')
    if raw in ('sauf', 'sauve', 'saufs', 'sauves'): return p == 'et' and p2 in ('sain', 'saine', 'sains', 'saines')
    if raw in ('fait', 'faits'):
        if raw == 'faits': return p in ('les', 'des', 'ces', 'aux', 'hauts', 'ses', 'vos', 'tes', 'de', 'quelques', 'nos') and p2 not in ('sont',)
        return p in ('le', 'du') and n in ('que', 'qu', 'de', 'd') or p == 'un' and n not in ('de',) or p in ('au', 'ce') and n in ('', 'que') and p == 'ce'
    return False
_KFR = {'son': 'son/noun', 'pas': 'pas/noun', 'être': 'être/noun', 'ton': 'ton/noun', 'vers': 'vers/noun', 'sous': 'sou/noun', 'sauf': 'sauf/adjective', 'saufs': 'sauf/adjective',
        'sauve': 'sauf/adjective', 'sauves': 'sauf/adjective', 'fait': 'fait', 'faits': 'fait'}
DE_DET = _s('das dem des ein einem eines mein meinem dein deinem sein seinem ihr ihrem unser unserem unserm euer eurem dieses diesem jedes jedem kein keinem im ins vom am zum beim ganzes ganzen wahres großes gutes')
_KDE = {'gen': 'gen/noun', 'können': 'können/noun', 'nichts': 'nichts/noun', 'jenseits': 'jenseits/noun', 'gegenüber': 'gegenüber/noun', 'paar': 'paar/noun', 'sein': 'sein/noun',
        'mithilfe': 'mithilfe/noun', 'etwas': 'etwas/noun', 'bitte': 'bitte/noun', 'samt': 'samt/noun', 'trotz': 'trotz/noun'}
MOEGEN = _s('mag magst mögt mochte mochten mochtest gemocht mögen')
def _de(raw, toks, i, p2, p, n, start, lines):
    s = toks[i][0]
    if raw in MOEGEN: return 'mögen/verb' if not (n == 'sein' or p == 'sein' or raw == 'mögen' and s[:1].isupper() or n and re.fullmatch(r'[a-zäöüß]+[^i]en|sein', n) and toks[i + 1][0][:1].islower() and n not in _s('diesen keinen meinen deinen seinen ihren einen jeden den unseren vielen allen') and raw in ('mag', 'mögen')) else None
    if raw not in _KDE or not s[:1].isupper() or len(s) > 1 and s.isupper(): return None
    if raw == 'gen': return 'gen/noun' if p in DE_DET or p in _s('dieses jenes jedes einzelnes bestimmtes') else None
    if start: return None
    if raw == 'nichts': return 'nichts/noun' if p in _s('dem ins im das des vom') or p == 'in' and n in ('aufgelöst', 'auflösen', 'auf', 'aufzulösen', 'verschwunden') else None
    if raw in ('können', 'sein', 'etwas', 'mithilfe', 'bitte', 'trotz'):
        ok = {'können': DE_DET, 'sein': _s('das dem zum ganzes mit und'), 'etwas': _s('gewisse gewissen dieses besondere kleine kleines ein das'), 'bitte': _s('eine meine deine die der einer meiner deiner ihre ihrer seine seiner diese dieser kleine große letzte keine unsere auf'),
              'mithilfe': _s('meine deine ihre seine eure unsere die der meiner deiner ihrer eurer unserer tatkräftige'), 'trotz': _s('aus dem ihrem seinem reinem mit der')}[raw]
        return _KDE[raw] if p in ok else None
    return _KDE[raw]                                                   # jenseits, gegenüber, paar, samt with a capital inside a sentence
NEW1229 = {'en': frozenset(('kind', 'pretty')), 'fr': frozenset(), 'de': frozenset()}       # not yet divided by the general corpus (thirteenth build)
FORMS = {'en': frozenset(ALWAYS['en']) | frozenset(_KIND), 'fr': frozenset(ALWAYS['fr']) | frozenset(_KFR), 'de': frozenset(ALWAYS['de']) | frozenset(CAP['de']) | frozenset(_KDE) | MOEGEN}
def decide(lang, toks, i, near, start=False, lines=None):
    """near: the two words before and the two after (none across the end of a sentence); start: a sentence begins with the word"""
    raw = toks[i][1]
    if raw in ALWAYS[lang]: return ALWAYS[lang][raw]
    p2, p, n, n2 = near; s = toks[i][0]
    if lang == 'en': return _KIND[raw] if _en(raw, s, p2, p, n, n2, s[:1].isupper() and not s.isupper(), bool(start), lines) else None
    if lang == 'fr': return _KFR[raw] if _fr(raw, p2, p, n, n2, lines) else None
    if raw in CAP['de']: return CAP['de'][raw] if s[:1].isupper() else None
    return _de(raw, toks, i, p2, p, n, start, lines)
