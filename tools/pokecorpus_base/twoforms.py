"""Word forms that belong to two dictionary words, told apart by the words beside them (step 1.4 of drafts/proposed-method.md); (new, 12-27).

forms.py gives a word form one dictionary form, whatever the line says. That is right for most, but it files whole tenses of a verb apart
from the verb where the form is also a word of its own: "you left the lab" under "left", "that means" under "means", French "il est
parti" under "parti" (a political party), "en regardant" under "regardant" (fussy). The user, 12-26: "similar to words of the same
lemma being counted separately". decide() looks at the words before and after:
  English  left (leave, or the direction), means (mean, or a means), remains (remain, or what is left of something), lives (live, or the
           plural of life), leaves (leave, or the plural of leaf); thought (think, or a thought), building (build, or a house), shot (shoot,
           or a shot), bit (bite, or a bit), bound (bind, or bound to), lay (lay, or the past of lie), bore (bear, or a bore), wound (wind,
           or a wound), dove (dive, or the bird), halves (halve, or the plural of half), stranger (strange, or a stranger), glasses.
  French   spellings that are a verb form and a noun or an adjective (porte, compte, reste, continue), and participles that are nouns as
           well (parti, vue, écrit): french_readings.py; est (east) and été (summer), or être; present participles (regardant, tenant):
           the verb after en, after a weak pronoun, or before an object.
  German   a noun with a capital, a verb or an adjective without (die Macht, er macht; meine Bleibe, ich bleibe; Jungen, jungen). A capital at
           the beginning of a sentence says nothing: there the word after it decides (Kämpfe gegen mich! Kämpfe sind toll). Words written in
           capitals throughout keep the word forms.py gives them. heißen, lauten, reiche, schick, irre, weise and gefallen have rules of
           their own.
Where the line is a message of PokéCorpus, its other versions help: French, German and Japanese with left, lives and leaves (gauche, vie,
feuille), English with gefallen and gewohnt. Everything else keeps the one dictionary form of its word form.
The other franchises' text goes through the same rules (steps35/others.py), and so does every sentence of the general corpus from its
eleventh build on (tools/keyness/sentence_forms.py, branch general-corpus), with the version of these rules that it had then; what has changed
here since is put right in its counts by steps35/general_rates.py.
marks() gives decide() the ends of sentences; no neighbour is looked for across one.
The forms: inputs/two_forms.tsv (word_forms/two_forms.py says how they were found) and inputs/readings_fr.tsv (word_forms/readings_fr.py)."""
import os, csv, re, collections
import french_readings as FR
def _s(x): return frozenset(x.split())
# ---- English
POSS = _s('my your his her its our their')
LEFT_BEFORE = POSS | _s('align aligned the a far upper lower top bottom turn turned turning to rotate rotated l press pressing right slightly go going face facing move moving look looking hard on from played plays playing enter exit exits stage veer veered swing swung bear')
LEFT_AFTER = _s('bundle alliance party winger scapula clavicle humerus femur tibia parenthesis bracketed ventricular ventricle atrium atrial bank banks field fielder midfield midfielder winger flank knee bracket column turn hemisphere lung kidney temple breast cheek ankle elbow forearm thigh hip lobe wingers halfback libertarians libertarian wingers hand hands handed hander handers side arm eye eyes stick button leg foot paw wing ear horn thumb fang fangs right corner page sided click shoulder claw pincer brain lane')
LEFT_NOT_AFTER = _s('over overs behind to the a an me him them us you it for in at out off here with home')
MEANS_BEFORE = POSS - {'her'} | _s('have has had having as with without through where when into toward towards using use used uses for from against between under beyond within find finds found finding devise devised provide provides provided providing give given lack lacked lacking seek sought offer offered afford coercive gentle unscrupulous legal legitimate illegal sole violent peaceful nonviolent practical effective efficient efficacious modest ample independent alternative mechanical technical technological electronic electrical physical chemical visible sufficient adequate poor simple simplest same proper normal usual ordinary natural human foul fair private public limited slender moderate primary main principal chief obvious convenient economic political military diplomatic magical additional available appropriate suitable conventional traditional surgical statistical mathematical regulatory constitutional democratic honest dishonest direct indirect several numerous all both whatever whichever disguised insidious cunning secret covert limited a the any no other artificial many scientific every certain such these those important perfect current some various by of necessary different best financial')
REMAINS_BEFORE = POSS | _s('the these those fossilized ancient skeletal human charred earthly')
LIVES_BEFORE = POSS | _s('whose further half parallel unravelling unraveling nine love extra fewest fewer more married secret inner social sex working spiritual real separate double adult professional political public domestic religious entire respective former present future ordinary normal quiet simple sordid short shorter hard innocent civilian american english jewish christian claim claims claimed claiming cost costing spare spared sparing rebuild change changed changing touch touched take takes taking took ruin ruined enrich improve improved improving the s past daily everyday other own whole two many more these those of different several both nine budding young human innocent new some save saved saving in into three countless few previous personal private busy fulfilling happy better peaceful precious nine lost longer long full risk risked risking lose losing lost people pokémon')
LEAF_VERB_BEFORE = _s('it he she that which who this also always often never usually still pokémon one what simply suddenly rarely really and')
LEAF_VERB_AFTER = _s('this every each the a an it you them him me us its no behind his her their your my nothing only just everything plenty something little home one people targets foes opponents')
# ---- French
DET = _s('le la l les un une des du au aux ce cet cette ces son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs quel quelle quels quelles chaque quelque quelques plusieurs deux trois quatre cinq six aucun aucune nul')
ETRE = _s('suis es est sommes êtes sont étais était étions étiez étaient serai seras sera serons serez seront serait seraient sois soit soient soyez être été fut semble semblent paraît parait reste devient rend rends rendre')
DEG = _s('très si plus trop aussi assez vraiment moins tellement bien super hyper plutôt extrêmement encore toujours pas peu particulièrement franchement carrément absolument complètement totalement terriblement incroyablement')
WEAK = _s('se s me m te t y ne n'); WEAK2 = WEAK | _s('le la l les lui leur nous vous en')
OBJ = _s('le la les l un une des son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs ce cet cette ces qu que cela ça chaque plusieurs tout tous toute toutes deux trois quelque quelques ainsi sur dans vers contre avec à au aux par')

# ---- German
INF_BEFORE = _s('das dem zum beim vom am im ins ans aufs übers fürs dieses jedes gemeinsames gemeinsame ständiges ewiges ums durchs lautes leises helles')
PLURAL_BEFORE = _s('die den der zwei drei vier fünf viele vielen keine keinen meine meinen deine deinen seine seinen ihre ihren unsere unseren eure euren diese diesen jene alle allen einige einigen mehrere mehreren manche beide beiden welche solche paar')
VERB_AFTER = _s('ich du er sie es wir ihr man mich dich sich uns euch mir dir ihm ihn ihnen doch mal bitte nicht nur jetzt nun den dem das ein eine einen einem einer mein meine meinen meinem meiner dein deine deinen deinem deiner sein seine seinen seinem seiner ihre ihren ihrem ihrer unser unsere unseren euer eure euren gegen so hier da schon einfach auch noch immer weiter lieber gut dort dorthin mit dabei daran danach darauf diese dieses diesen diesem nichts etwas alle alles viel viele weitere ruhig erst zuerst schnell besser niemals nie ja lass nich daher gefälligst unbedingt möglichst erneut außerdem später hin her sicher dafür zuvor zunächst bloß')
# commands that open a sentence (Pass auf! Schau genau hin): the verb, but not before a verb or a genitive (Kämpfe sind toll) nor alone without a "!"
START_VERB = _s('kämpfe suche bleibe schau spiele sorge stelle reise versuche pass gewinne tritt fang verstecke feier rate besuche rufe ruf schreie laufe grüße beweise baue fliege leiste pflege verlass schneide leuchte dreh macht würde waren glaube teile')
NOUN_AFTER = _s('sind ist war waren wurden sollten lassen zwischen hat haben hatte hatten kann können konnte muss müssen musste wird werden wurde soll sollen sollte darf dürfen macht machen bedeutet bedeuten gehört gehören lauern fehlen fehlt geht gehen kommt kommen steht stehen verbessern verbessert des von und oder sowie statt')
# past and third-person forms, which seldom begin a sentence: the noun there, but before a pronoun
PAST = _s('gerät stand klang tat taten griff griffen schloss trank schwamm verband betrug zwang drang trieb riss rissen schnitt begriff verstand bedarf eintritt auftritt anstand bestand stahl rast waren gefahren angeboten angriffen begriffen sprachen gaben schienen wiesen gruben boten bauten wand strich maß floh schloß riß biss gebot vertrieb verbot unterschied aufstand austritt antritt ausstieg unterschieden betrieben aufbauten flossen spross last predigt haft wachs')
PRON = _s('ich du er sie es wir ihr man')
TABLE = collections.defaultdict(dict)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs', 'two_forms.tsv'), encoding='utf-8') as _f:
    for _r in csv.DictReader(_f, delimiter='\t'): TABLE[_r['language']][_r['form']] = (_r['counts_as'], _r['noun'], _r['rule'])
EN = {'left': 'leave', 'means': 'mean', 'remains': 'remain', 'lives': 'live', 'leaves': 'leave'}      # as a verb
EN_NOUN = {'left': 'left', 'means': 'means', 'remains': 'remains', 'lives': 'life', 'leaves': 'leaf'}
EN2 = frozenset('thought building bit shot bound lay stranger wound bore dove halves glasses'.split())       # words beside: _en2
EXTRA = {'de': {'heiße', 'heißen', 'lauten', 'reiche', 'schick', 'irre', 'weise', 'gefallen'}}
FORMS = {'en': frozenset(EN) | EN2, 'fr': frozenset(TABLE['fr']) | frozenset(FR.FORMS) | {'est', 'été'}, 'de': frozenset(TABLE['de']) | EXTRA['de']}
SHOWS = {'left': (r'\bgauches?\b', r'\b[Ll]ink(?:s|e|en|er|es)?\b|\b[Ll]inkshänd', r'左|ひだり'),
         'lives': (r'\bvies?\b', r'\bLebens?\b', r'命|人生|いのち|じんせい'),
         'leaves': (r'\bfeuill', r'\bBl[aä]tt|\bLaub|[a-zß]bl[aä]tt', r'葉|はっぱ|はを|リーフ')}
SHOWS = {k: tuple(re.compile(x) for x in v) for k, v in SHOWS.items()}
def votes(raw, lines):
    """how many of the French, German and Japanese versions show the noun (or the direction)"""
    return sum(bool(t and rx.search(t)) for rx, t in zip(SHOWS[raw], (lines.get('fr'), lines.get('de'), lines.get('ja') or lines.get('ja-Hrkt'))))
_END = re.compile(r'[.!?…:;„“”"»«()\[\]–—♪♥☆★~*•・|/]|\s-\s')
def starts(text, toks):
    """For each token: does a sentence begin with it (or may it, after a colon or a quotation mark)? Told by the marks before the token.
    2: it does, and a colon follows it (Tipp: …, Stimme: …, a label, so a noun). 3: it does, and it stands alone before an exclamation mark."""
    out, pos = [], 0
    for j, t in enumerate(toks):
        k = text.find(t[0], pos)
        if k < 0: out.append(True); continue
        b = j == 0 or bool(_END.search(text[pos:k])); pos = k + len(t[0])
        out.append((2 if text[pos:pos + 1] == ':' else 3 if text[pos:pos + 1] == '!' else True) if b else False)
    return out
MEANS_VERB = _s('which this that it he she who also literally roughly usually often really just probably generally simply undoubtedly apparently basically actually essentially always never still name word phrase term title i')
_ADJ = re.compile(r'(?:ive|ical|ous|able|ible|ful|less|ary|ory|iest)$')
EN_DET = POSS | _s('the a an this that these those another one no any some every each what')
EN_OBJ = POSS | _s('the a an this that these those it them him me us you up another more some one new')
BE = _s('am is are was were be been being m re ain')
HAVE = _s('have has had having ve d')
PRONS = _s('i he she it they we you who')
THOUGHT_BEFORE = EN_DET | _s('abstract rational critical logical creative philosophical medieval christian islamic greek economic scientific independent original clear further little much chinese european american feminist jewish hindu buddhist marxist anarchist liberal conservative radical legal social historical of in with without into for second happy scary nice interesting good first last mere very deep passing random lovely pleasant sobering terrifying strange horrible comforting cheerful serious careful human single modern western political religious free lost happier kind such own final conscious whose')
SHOT_VERB_BEFORE = PRONS | HAVE | BE | _s('got get gets getting and which that then')
SHOT_VERB_AFTER = _s('down out up through at me him it them us from by past into off with across back')
LIE_AFTER = _s('in on at beneath under dormant sleeping ahead before within hidden beyond between there asleep motionless still unconscious abandoned undiscovered somewhere above behind below along around empty ruined scattered nearby outside inside')
LAY_BEFORE = _s('to will can could would may might must should shall do does did don didn doesn t not i you we they and ll d let')
def _en2(raw, p2, p, n, n2):
    """thought, building, shot ...: the dictionary form the words beside show"""
    if raw == 'thought': return 'thought' if p in THOUGHT_BEFORE and not (p in ('that', 'who', 'one', 'first', 'last', 'very') and n in ('it', 'i', 'he', 'she', 'you', 'they', 'we', 'the', 'that', 'of') and p2 not in EN_DET) else 'think'
    if raw == 'building':
        if n in EN_OBJ | {'up'} and p not in EN_DET - {'s'}: return 'build'
        if not n and p in ('at', 'for'): return 'build'
        return 'build' if p in BE | _s('start started starts starting finish finished begin began keep kept stop stopped enjoy by busy spent about without from while when') and n not in ('is', 'was', 'has', 'where', 'that', 'on', 'in') else 'building'
    if raw == 'bit':
        if p in ('a', 'little', 'tiny', 'every', 'one', 'by', 'wee', 'the', 'last', 'this', 'that', 'no'): return 'bit'
        return 'bite' if n in _s('me him her them us you my his their your its into off down through') and not (n == 'you' and n2 in ('are', 're')) or n in ('it', 'the', 'on', 'and') and p in PRONS else 'bit'
    if raw == 'shot':
        if p in EN_DET - {'that', 'one'} or _ADJ.search(p) or p in _s('best good great nice big long last first perfect cheap single final close head jump free'): return 'shot'
        return 'shoot' if p in PRONS or p in _s('footage film films scene scenes video videos movie movies episode episodes photographs pictures photos series season sequences') or p in BE | HAVE or p == 't' and p2 in _s('haven hasn hadn wasn weren isn aren') or n in SHOT_VERB_AFTER and p not in ('and', '') and n != 'at' or p in SHOT_VERB_BEFORE and n in SHOT_VERB_AFTER | EN_DET or n in ('dead', 'himself', 'herself', 'themselves') else 'shot'
    if raw == 'bound':
        if n in ('by', 'together', 'with', 'tightly', 'within', 'hand', 'books', 'and', 'up', 'in') or p in ('been', 'being') and n != 'to': return 'bind'
        return 'bind' if n == 'to' and p in BE | HAVE | {'and'} and n2 in EN_DET | {'him', 'her', 'them', 'one'} or p in HAVE or p in ('they', 'he', 'she', 'which', 'that') and n in EN_DET else 'bound'
    if raw == 'lay':
        if n == 'not' and n2 == 'in' or n == 'barren': return 'lie'
        if p in ('me', 'us', 'then', 'de') or n in ('it', 'them', 'him', 'her', 'me', 'you') and p not in ('there', 'which', 'what'): return 'lay'
        if p in LAY_BEFORE and not (p in ('i', 'they', 'we', 'you', 'and') and n in LIE_AFTER and n not in ('on', 'in')): return 'lay'
        if not p: return 'lie' if n in LIE_AFTER and n not in ('on', 'in') else 'lay'
        if p in ('he', 'she', 'it', 'there', 'who', 'which', 'what', 'that'): return 'lie'               # the past of lie: the past of lay is laid
        return 'lay' if n in EN_DET | _s('eggs down claim waste siege low bare off out') and n not in LIE_AFTER or p in ('the', 'a') else 'lie'
    if raw == 'stranger': return 'strange' if n in ('than', 'things', 'still') and p not in EN_DET or p in ('even', 'much', 'far', 'nothing', 'something', 'anything', 'things', 'lot', 'getting') else 'stranger'
    if raw == 'wound': return 'wind' if n in ('up', 'around', 'tightly', 'round', 'its', 'down') and p not in EN_DET | {'s', 'old', 'open'} or p in ('tightly', 'being') or p in HAVE else 'wound'
    if raw == 'bore': return 'bore' if not p or p in BE | EN_DET | _s('to can or t will could would not such total tidal smooth full inch caliber calibre cylinder rifle') or n in _s('into through down hole holes me us') else 'bear'
    if raw == 'dove': return 'dive' if n in _s('into in down under headfirst for right deep deeper beneath back straight off head to') and p not in EN_DET - {'that'} or p in PRONS else 'dove'
    if raw == 'halves': return 'halve' if n in EN_DET | _s('damage physical special attack speed') and p not in _s('two both the into in equal of bottom top') else 'half'
    return 'glass' if n == 'of' or p in ('two', 'three', 'empty', 'wine') else 'glasses'
def marks(lang, text, toks):
    """what decide() needs to know about the marks between the words"""
    return FR.marks(text, toks) if lang == 'fr' else starts(text, toks)
def _near(toks, i, start):
    """the two words before and the two after; none across the end of a sentence (start: the list of starts())"""
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    p2, p, n, n2 = r(i - 2), r(i - 1), r(i + 1), r(i + 2)
    if start:
        if start[i]: p2 = p = ''
        elif i > 1 and start[i - 1]: p2 = ''
        if i + 1 < len(toks) and start[i + 1]: n = n2 = ''
        elif i + 2 < len(toks) and start[i + 2]: n2 = ''
    return p2, p, n, n2
def _en(raw, toks, i, lines, start=None):
    p2, p, n, n2 = _near(toks, i, start)
    if raw == 'means':
        if p in MEANS_VERB: return False
        return p in MEANS_BEFORE and not (n in ('that', 'he', 'she', 'it', 'you', 'we', 'they', 'i') and p not in POSS) or n == 'of' and n2 != 'course' or p == 'all' and p2 == 'by' or p == 'only' and p2 in ('the', 'its', 'his', 'your') or n in ('toward', 'towards', 'whereby') or bool(_ADJ.search(p)) and n not in EN_DET
    if raw == 'remains': return p in REMAINS_BEFORE or n in ('were', 'are', 'of') and p not in ('it', 'he', 'she', 'what', 'that', 'still', 'only', 'nothing', 'little', 'all', 'and', 'one')
    v = votes(raw, lines) if lines else None
    if raw == 'left':
        g = (p in LEFT_BEFORE or n in LEFT_AFTER or p in ('and', 'or') and p2 == 'right' or n in ('and', 'or') and n2 == 'right') and not (n in LEFT_NOT_AFTER and p not in POSS | {'the', 'turn', 'far'})
        return g or bool(v)
    if raw == 'lives':
        weak = p in ('pokémon', 'people', 's', 'lost')
        plural = len(p) > 3 and p.endswith('s') and not p.endswith(('ss', 'us', 'is')) and not toks[i - 1][0][:1].isupper() and p not in ('always', 'sometimes', 'perhaps')
        g = n == 'of' or (p in LIVES_BEFORE or plural) and not ((weak or plural or p in ('more', 'american', 'english')) and n in ('in', 'on', 'at', 'with', 'here', 'there', 'by', 'deep', 'inside', 'near', 'within', 'under', 'somewhere', 'and'))
        return g and not (weak and v == 0) or v is not None and v >= 2
    if p in POSS or p in ('the', 'these', 'those', 'fallen', 'dead', 'dry', 'fresh', 'green', 'of', 'two', 'three', 'four', 'shiny', 'sharp'): return True
    g = not (p in LEAF_VERB_BEFORE and p != 'and' or n in LEAF_VERB_AFTER)
    if v is None: return g
    return v >= 2 or v == 1 and g or g and (p in POSS or p in ('the', 'fallen', 'dead', 'dry', 'fresh', 'green', 'fine', 'shredded', 'windblown', 'eat', 'eats', 'eating', 'of', 'some', 'many', 'two', 'four', 'shiny'))
def _fr(raw, toks, i, mark=None):
    if raw in FR.FORMS: return FR.decide(toks, i, mark)
    if raw in ('est', 'été'):                                          # vers l'est, en été
        r = lambda j: toks[j][1] if 0 <= j < len(toks) and not (mark and any(mark[j + 1:i + 1])) else ''
        p, p2 = r(i - 1), r(i - 2)
        if raw == 'été': return raw if p in ('l', 'd', 'en', 'cet', 'un', 'plein', 'bel', 'chaque') and p2 not in ('ne', 'n', 'je', 'tu', 'il', 'elle', 'on') else None
        nx = toks[i + 1][1] if i + 1 < len(toks) else ''
        return raw if p == 'l' and (p2 in ('à', 'vers', 'de', 'd', 'dans', 'par', 'sur', 'et', 'ou', 'jusqu', 'plus', 'pour', 'depuis') or not p2 and nx in ('de', 'du', 'd')) or p == 'plein' or p == 'd' and p2 in ('ouest', 'vent', 'pays') else None
    v, _, rule = TABLE['fr'][raw]
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    p, p2, n = r(i - 1), r(i - 2), r(i + 1)
    if p == 'en' or p in WEAK2 and p2 == 'en' or p in WEAK: return v
    if rule == 'ant-own': return None
    if (n in OBJ or n in WEAK) and p not in DET and p not in ETRE and p not in DEG: return v
    return v if rule == 'ant-verb' and p not in DET and p not in ETRE and p not in DEG else None
SEIN = _s('ist sind war waren sei seien wäre wären bin bist gewesen'); HAB = _s('hat haben hatte hatten habe hast habt hätte hätten')
_DE_ENDING = re.compile(r'(?:en|es|e)$')
def _de(raw, toks, i, start, nstart, lines):
    s = toks[i][0]; low = not s[:1].isupper(); caps = len(s) > 1 and s.isupper()
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    p = '' if start else r(i - 1); n = '' if nstart else r(i + 1)
    nxt = i + 1 < len(toks) and toks[i + 1][0][:1].isupper() and not nstart
    if raw == 'heiße': return 'heißen' if 'ich' in (r(i - 1), r(i + 1)) else 'heiß'
    if raw == 'heißen':                                              # die heißen Quellen, Heißen Dank; wie soll es heißen, wir heißen Max
        if n in ('sie', 'wir', 'ihr') and (start or low): return 'heißen'
        if not low and not caps: return 'heiß' if nxt or not start else 'heißen'
        return 'heiß' if nxt and p not in ('sie', 'wir', 'ihr', 'willkommen', 'so', 'sollen', 'können') or n and not nxt and _DE_ENDING.search(n) and p in ('einen', 'der', 'die', 'den', 'dem', 'im', 'mit', 'am') else 'heißen'
    if raw == 'lauten':                                              # einen lauten Schrei; wie lauten eure Antworten
        return 'laut' if not low or nxt and p not in ('wie', 'so', 'sie', 'folgendermaßen', 'nun', 'hier') and p else 'lauten'
    if raw == 'reiche':                                              # eine reiche Ernte; ich reiche dir
        return 'reichen' if low and (p == 'ich' or n in ('ich', 'dir', 'mir', 'ihr', 'ihm', 'ihnen', 'euch', 'uns', 'meine', 'mein', 'meinen', 'die', 'das', 'den') and not nxt) else 'reich'
    if raw == 'schick':                                              # ich schick dir, Schick ein Pokémon; sehr schick
        return 'schicken' if p == 'ich' or n == 'ich' or n in ('mir', 'mich', 'dir', 'dich', 'ihn', 'ein', 'eine', 'einen', 'uns', 'euch', 'dein', 'deine', 'deinen') or start and n in ('es', 'sie', 'das', 'die', 'den') else 'schick'
    if raw == 'irre':                                                # wenn ich mich nicht irre; irre gut, in die Irre
        return 'irren' if low and ('ich' in (r(i - 1), r(i - 2), r(i - 3), r(i - 4)) and 'mich' in (r(i - 1), r(i - 2), r(i - 3)) or n in ('ich', 'mich') or p == 'ich') else 'irre'
    if raw == 'gefallen':                                            # sind gefallen, in Ungnade gefallen; das hat mir gefallen
        before = {r(j) for j in range(max(0, i - 7), i)}
        if low and (not lines or not lines.get('en')): return 'fallen' if n in SEIN or p in ('ungnade', 'ohnmacht', 'tief', 'schwer', 'opfer') or before & SEIN and not before & HAB else 'gefallen'
        if low and before & SEIN and not before & HAB and p in ('himmel', 'boden', 'kopf', 'ungnade', 'ohnmacht'): return 'fallen'
        return 'fallen' if low and lines and re.search(r'\b(?:fell|fall(?:s|en|ing)?|dropp?(?:ed|s)?|collapsed)\b', (lines.get('en') or '').lower()) else 'gefallen'
    if raw == 'weise' : return ('weisen' if r(i - 1) == 'ich' or r(i + 1) in ('dich', 'sie', 'ihn', 'euch', 'darauf') else 'weise') if low else 'weise'
    lo, up, rule = TABLE['de'][raw]
    if rule.startswith('english:'):                                  # hier gewohnt (lived here); das bin ich gewohnt (used to it)
        return up if lines and re.search(rule[8:], (lines.get('en') or '').lower()) else lo
    if rule.startswith('name:'):                                     # Violette (Jacinthe), violette Blüten
        return up if not low and (re.search(rule[5:], lines.get('en') or '', re.I) if lines and lines.get('en') else not start) else lo
    if low: return lo
    if caps: return None
    if rule == 'adjective': return lo if nxt else up          # Weite Wüste; das Weite suchen
    if start == 2 and not rule.startswith('infinitive'): return up         # Tipp: …
    if rule == 'start-low': return lo if start else up        # wegen, all, haut: words that begin sentences; der Weg, das All, die Haut do not alone
    if rule == 'start-adjective': return lo if start and nxt else up
    if rule.startswith('infinitive'):                                # beim Fliegen, vom langen Sitzen; zwei Fliegen, von den Sitzen
        q = r(i - 2) if i > 1 and toks[i - 1][0][:1].islower() and _DE_ENDING.search(p) else ''       # an adjective between
        if start or p in INF_BEFORE or q in INF_BEFORE and p not in PLURAL_BEFORE: return lo
        if rule == 'infinitive': return up
        return up if p in PLURAL_BEFORE or q in PLURAL_BEFORE else lo
    if start == 3 and raw in ('kämpfe', 'schau', 'fang', 'suche', 'pass', 'versuche', 'tritt', 'bleibe', 'fliege', 'laufe', 'dreh', 'spiele'): return lo         # Kämpfe! Schau!
    if start and raw in START_VERB: return up if not n or n in NOUN_AFTER or n == 'der' and raw not in ('tritt', 'würde', 'waren', 'glaube', 'schau') else lo
    if start and raw == 'ziele': return lo if n in ('auf', 'nach', 'gut', 'genau') else up
    if start: return lo if r(i + 1) in (PRON if raw in PAST else VERB_AFTER) else up
    return up
def decide(lang, toks, i, start=None, lines=None):
    """The dictionary form the words beside token i show, or None (the form's usual one). toks: (surface, raw, part of speech or kind, flag);
    start: the list of starts() (English, German) or of french_readings.marks() (French); lines: the message in the other languages, if there is one."""
    raw = toks[i][1]
    if raw not in FORMS.get(lang, ()): return None
    if lang == 'en':
        if raw in EN2: return _en2(raw, *_near(toks, i, start))
        return (EN_NOUN if _en(raw, toks, i, lines, start) else EN)[raw]
    if lang == 'fr': return _fr(raw, toks, i, start)
    st = start[i] if start else False; ns = start[i + 1] if start and i + 1 < len(toks) else True
    return _de(raw, toks, i, st, ns, lines)
