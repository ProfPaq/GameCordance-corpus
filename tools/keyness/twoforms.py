"""Word forms that belong to two dictionary words, told apart by the words beside them (step 1.4 of drafts/proposed-method.md); (new, 12-27).

Copied from branch pokecorpus-base (tools/pokecorpus_base/twoforms.py, commit 5cb4b82), rules unchanged; only the place of the list differs
(two_forms.tsv beside this file instead of inputs/). sentence_forms.py calls it for the general corpus. One entry of the list is corrected:
betrug, small, is the past of betragen (to amount to), not of betrügen (that is betrog).

forms.py gives a word form one dictionary form, whatever the line says. That is right for most, but it files whole tenses of a verb apart
from the verb where the form is also a word of its own: "you left the lab" under "left", "that means" under "means", French "il est
parti" under "parti" (a political party), "en regardant" under "regardant" (fussy). The user, 12-26: "similar to words of the same
lemma being counted separately". decide() looks at the words before and after:
  English  left (leave, or the direction), means (mean, or a means), remains (remain, or what is left of something), lives (live, or the
           plural of life), leaves (leave, or the plural of leaf);
  French   past participles that are nouns or adjectives as well (parti, passé, aperçu, mise, arrivée): the verb after a form of avoir
           or être; present participles (regardant, tenant): the verb after en, after a weak pronoun, or before an object.
  German   a noun with a capital, a verb or an adjective without (die Macht, er macht; meine Bleibe, ich bleibe; Jungen, jungen). A capital at
           the beginning of a sentence says nothing: there the word after it decides (Kämpfe gegen mich! Kämpfe sind toll), as it does
           in words written in capitals throughout, which keep the word forms.py gives them.
Where the line is a message of PokéCorpus, the French, German and Japanese versions help with left, lives and leaves (gauche, vie, feuille).
Everything else keeps the one dictionary form of its word form. The other franchises' text goes through the same rules (steps35/others.py);
the general corpus has no lines to read, so its uses of such a form are divided as PokéCorpus divides them, in German by its counts of capitals
(steps35/general_rates.py). The forms: inputs/two_forms.tsv (word_forms/two_forms.py says how they were found)."""
import os, csv, re, collections
def _s(x): return frozenset(x.split())
# ---- English
POSS = _s('my your his her its our their')
LEFT_BEFORE = POSS | _s('the far upper lower top bottom turn turned turning to rotate rotated l press pressing right slightly go going face facing move moving look looking hard')
LEFT_AFTER = _s('hand hands handed hander handers side arm eye eyes stick button leg foot paw wing ear horn thumb fang fangs right corner page sided click shoulder claw pincer brain lane')
LEFT_NOT_AFTER = _s('over overs behind to the a an me him them us you it for in at out off here with home')
MEANS_BEFORE = POSS - {'her'} | _s('a the any no other artificial many scientific every certain such these those important perfect current some various by of necessary different best financial')
REMAINS_BEFORE = POSS | _s('the these those fossilized ancient skeletal human charred earthly')
LIVES_BEFORE = POSS | _s('the s past daily everyday other own whole two many more these those of different several both nine budding young human innocent new some save saved saving in into three countless few previous personal private busy fulfilling happy better peaceful precious nine lost longer long full risk risked risking lose losing lost people pokémon')
LEAF_VERB_BEFORE = _s('it he she that which who this also always often never usually still pokémon one what simply suddenly rarely really and')
LEAF_VERB_AFTER = _s('the a an it you them him me us its no behind his her their your my nothing only just everything plenty something little home one people targets foes opponents')
# ---- French
AUX = _s('ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait aurions auriez auraient aie aies ait ayons ayez aient avoir ayant suis es est sommes êtes sont étais était étions étiez étaient serai seras sera serons serez seront serais serait seraient serions seriez soit sois soient soyez soyons être étant été fut furent fus')
ADV = _s('pas plus bien jamais déjà enfin toujours vraiment encore rien trop beaucoup presque aussi juste finalement complètement même mal tous toutes ensuite souvent longtemps peut-être tellement assez également parfaitement totalement simplement bientôt soudainement il elle je tu ils elles on nous vous donc')
DET = _s('le la l les un une des du au aux ce cet cette ces son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs quel quelle quels quelles chaque quelque quelques plusieurs deux trois quatre cinq six aucun aucune nul')
ETRE = _s('suis es est sommes êtes sont étais était étions étiez étaient serai seras sera serons serez seront serait seraient sois soit soient soyez être été fut semble semblent paraît parait reste devient rend rends rendre')
DEG = _s('très si plus trop aussi assez vraiment moins tellement bien super hyper plutôt extrêmement encore toujours pas peu particulièrement franchement carrément absolument complètement totalement terriblement incroyablement')
WEAK = _s('se s me m te t y ne n'); WEAK2 = WEAK | _s('le la l les lui leur nous vous en')
OBJ = _s('le la les l un une des son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs ce cet cette ces qu que cela ça chaque plusieurs tout tous toute toutes deux trois quelque quelques ainsi sur dans vers contre avec à au aux par')

# ---- German
INF_BEFORE = _s('das dem zum beim vom am im ins ans aufs übers fürs dieses jedes gemeinsames gemeinsame ständiges ewiges ums durchs')
VERB_AFTER = _s('ich du er sie es wir ihr man mich dich sich uns euch mir dir ihm ihn ihnen doch mal bitte nicht nur jetzt nun den dem das ein eine einen einem einer mein meine meinen meinem meiner dein deine deinen deinem deiner sein seine seinen seinem seiner ihre ihren ihrem ihrer unser unsere unseren euer eure euren gegen so hier da schon einfach auch noch immer weiter lieber gut dort dorthin mit dabei daran danach darauf diese dieses diesen diesem nichts etwas alle alles viel viele weitere ruhig erst zuerst schnell besser niemals nie ja lass')
# past and third-person forms, which seldom begin a sentence: the noun there, but before a pronoun
PAST = _s('gerät stand klang tat taten griff griffen schloss trank schwamm verband betrug zwang drang trieb riss rissen schnitt begriff verstand bedarf eintritt auftritt anstand bestand stahl rast waren gefahren angeboten angriffen begriffen sprachen gaben schienen wiesen gruben boten bauten')
PRON = _s('ich du er sie es wir ihr man')
TABLE = collections.defaultdict(dict)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'two_forms.tsv'), encoding='utf-8') as _f:
    for _r in csv.DictReader(_f, delimiter='\t'): TABLE[_r['language']][_r['form']] = (_r['counts_as'], _r['noun'], _r['rule'])
EN = {'left': 'leave', 'means': 'mean', 'remains': 'remain', 'lives': 'live', 'leaves': 'leave'}      # as a verb
EN_NOUN = {'left': 'left', 'means': 'means', 'remains': 'remains', 'lives': 'life', 'leaves': 'leaf'}
EXTRA = {'de': {'heiße', 'weise', 'gefallen'}}
FORMS = {'en': frozenset(EN), 'fr': frozenset(TABLE['fr']), 'de': frozenset(TABLE['de']) | EXTRA['de']}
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
    2: it does, and a colon follows it (Tipp: …, Stimme: …, a label, so a noun)."""
    out, pos = [], 0
    for j, t in enumerate(toks):
        k = text.find(t[0], pos)
        if k < 0: out.append(True); continue
        b = j == 0 or bool(_END.search(text[pos:k])); pos = k + len(t[0])
        out.append(2 if b and text[pos:pos + 1] == ':' else b)
    return out
def _en(raw, toks, i, lines):
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    p2, p, n, n2 = r(i - 2), r(i - 1), r(i + 1), r(i + 2)
    if raw == 'means': return p in MEANS_BEFORE or n == 'of' and n2 != 'course' or p == 'all' and p2 == 'by' or p == 'only' and p2 in ('the', 'its', 'his', 'your')
    if raw == 'remains': return p in REMAINS_BEFORE
    v = votes(raw, lines) if lines else None
    if raw == 'left':
        g = (p in LEFT_BEFORE or n in LEFT_AFTER or p in ('and', 'or') and p2 == 'right' or n in ('and', 'or') and n2 == 'right') and not (n in LEFT_NOT_AFTER and p not in POSS | {'the', 'turn', 'far'})
        return g or bool(v)
    if raw == 'lives':
        weak = p in ('pokémon', 'people', 's', 'lost')
        g = p in LIVES_BEFORE and not (weak and n in ('in', 'on', 'at', 'with', 'here', 'there', 'by', 'deep', 'inside', 'near', 'within', 'under', 'somewhere', 'and'))
        return g and not (weak and v == 0) or v is not None and v >= 2
    g = not (p in LEAF_VERB_BEFORE and p != 'and' or n in LEAF_VERB_AFTER)
    if v is None: return g
    return v >= 2 or v == 1 and g or g and (p in POSS or p in ('the', 'fallen', 'dead', 'dry', 'fresh', 'green', 'fine', 'shredded', 'windblown', 'eat', 'eats', 'eating', 'of', 'some', 'many', 'two', 'four', 'shiny'))
def _fr(raw, toks, i):
    v, _, rule = TABLE['fr'][raw]
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    p, p2, n = r(i - 1), r(i - 2), r(i + 1)
    if rule == 'aux':
        j, k = i - 1, 0
        while j >= 0 and k < 3 and toks[j][1] in ADV and toks[j][1] not in AUX: j -= 1; k += 1
        return v if j >= 0 and toks[j][1] in AUX else None
    if p == 'en' or p in WEAK2 and p2 == 'en' or p in WEAK: return v
    if rule == 'ant-own': return None
    if (n in OBJ or n in WEAK) and p not in DET and p not in ETRE and p not in DEG: return v
    return v if rule == 'ant-verb' and p not in DET and p not in ETRE and p not in DEG else None
def _de(raw, toks, i, start, nstart, lines):
    s = toks[i][0]; low = not s[:1].isupper()
    r = lambda j: toks[j][1] if 0 <= j < len(toks) else ''
    if raw == 'heiße': return 'heißen' if 'ich' in (r(i - 1), r(i + 1)) else 'heiß'
    if raw == 'gefallen':
        return 'fallen' if low and lines and re.search(r'\b(?:fell|fall(?:s|en|ing)?|dropp?(?:ed|s)?|collapsed)\b', (lines.get('en') or '').lower()) else 'gefallen'
    if raw == 'weise' : return ('weisen' if r(i - 1) == 'ich' or r(i + 1) in ('dich', 'sie', 'ihn', 'euch', 'darauf') else 'weise') if low else 'weise'
    lo, up, rule = TABLE['de'][raw]
    if rule.startswith('english:'):                                  # hier gewohnt (lived here); das bin ich gewohnt (used to it)
        return up if lines and re.search(rule[8:], (lines.get('en') or '').lower()) else lo
    if rule.startswith('name:'):                                     # Violette (Jacinthe), violette Blüten
        return up if not low and (re.search(rule[5:], lines.get('en') or '', re.I) if lines and lines.get('en') else not start) else lo
    if low: return lo
    if len(s) > 1 and s.isupper(): return None
    nxt = i + 1 < len(toks) and toks[i + 1][0][:1].isupper() and not nstart
    if rule == 'adjective': return lo if nxt else up          # Weite Wüste; das Weite suchen
    if start == 2 and rule != 'infinitive': return up         # Tipp: …
    if rule == 'start-low': return lo if start else up        # wegen, all, haut: words that begin sentences; der Weg, das All, die Haut do not alone
    if rule == 'start-adjective': return lo if start and nxt else up
    if start: return lo if rule == 'infinitive' or r(i + 1) in (PRON if raw in PAST else VERB_AFTER) else up
    return lo if rule == 'infinitive' and r(i - 1) in INF_BEFORE else up
def decide(lang, toks, i, start=None, lines=None):
    """The dictionary form the words beside token i show, or None (the form's usual one). toks: (surface, raw, part of speech or kind, flag);
    start: the list of starts() (German); lines: the message in the other languages, if there is one."""
    raw = toks[i][1]
    if raw not in FORMS.get(lang, ()): return None
    if lang == 'en': return (EN_NOUN if _en(raw, toks, i, lines) else EN)[raw]
    if lang == 'fr': return _fr(raw, toks, i)
    st = start[i] if start else False; ns = start[i + 1] if start and i + 1 < len(toks) else True
    return _de(raw, toks, i, st, ns, lines)
