"""German spellings that belong to two words and that the capital letter alone does not tell apart (step 1.4 of drafts/proposed-method.md);
(new, 12-27). twoforms.py has the table for the others (die Macht, er macht).

Three kinds, all told by the words beside:
  an adjective and a verb, both written small: von weichem, einen weichen Boden (weich), nicht von der Stelle weichen (weichen); meine lieben
      Zuschauer (lieb), alle lieben Pokémon (lieben); eine schicke Uhr, ich schicke dir. An adjective stands before its noun, which has a
      capital, or right after an article, a possessive, a number, a preposition or an adverb of degree; what stands beside ich is the verb.
  the participles of two verbs: hast du gehört (hören), das gehört mir (gehören); geraten (raten, geraten), gestanden (stehen, gestehen),
      angehört (anhören, angehören), erlegen (erlegen, erliegen), besessen (besitzen, or possessed), verziehen (verziehen, verzeihen).
  single words: wart (sein: ihr wart; warten: wart mal), halt (the particle; halten: halt dich fest), lauter (vor lauter Freude; laut: immer
      lauter), danke and bitte beside ich (danken, bitten), heißen, lauten, reiche, schick, irre, weise, gefallen, spitze, liebe.
Found by looking up every word form of the counted text in three word lists (HanTa, simplemma, spaCy) and reading the forms for which at least
two of them name another word than the base did, and by listing the adjectives and nouns that the text also has as verbs.
decide(toks, i, start, lines): the dictionary form, or None (the table of twoforms.py, or the form's usual word)."""
import re
def _s(x): return frozenset(x.split())
ART = _s('der die das den dem des ein eine einen einem einer eines nen ne ner nem mein meine meinen meinem meiner meines dein deine deinen deinem deiner deines sein seine seinen seinem seiner seines ihr ihre ihren ihrem ihrer ihres unser unsere unsre unseren unsren unserem unserer unseres euer eure euren eurem eurer eures kein keine keinen keinem keiner dieser diese dieses diesen diesem jeder jede jedes jeden jedem jene jenen jener viele vielen vieler einige einigen einiger mehrere mehreren mehrerer beide beiden beider manche manchen solche solchen solch welche welchen zwei drei vier fünf sechs sieben acht neun zehn im am zum zur vom beim ins ans mit von in aus bei nach ohne für auf über unter durch gegen an')
DEG = _s('so sooo soo sehr ganz äußerst besonders recht richtig echt total sonderlich wirklich ziemlich extrem unglaublich etwas ein wenig zu noch viel möglichst eher relativ überaus höchst teils ausgesprochen')
PRON = _s('ich du er sie es wir ihr man wer uns euch sich mich dich mir dir ihm ihn ihnen')
HAB = _s('hab habe hast hat haben habt hatte hattest hatten hattet hätte hättest hätten hättet haste gehabt habs hats habn ham')
SEIN = _s('ist sind war waren sei seien wäre wären bin bist seid gewesen is isses wart')
DAT = _s('mir dir ihm uns euch ihnen wem meinem meiner deinem deiner seinem seiner ihrem ihrer unserem unserer eurem eurer jemandem niemandem jemand')
PREP = _s('von bei mit nach aus über zu seit gegenüber vor auf an unter')
_END = re.compile(r'(?:en|es|e|er|em)$')
# verb, adjective; the adjective is the usual reading
ADJ_EN = {'wahren': ('wahren', 'wahr'), 'weichen': ('weichen', 'weich'), 'kühlen': ('kühlen', 'kühl'), 'würdigen': ('würdigen', 'würdig'), 'stillen': ('stillen', 'still'), 'dichten': ('dichten', 'dicht'), 'schlichten': ('schlichten', 'schlicht'),
          'gleichen': ('gleichen', 'gleich'), 'fertigen': ('fertigen', 'fertig'), 'trüben': ('trüben', 'trüb'), 'leeren': ('leeren', 'leer'), 'breiten': ('breiten', 'breit'), 'nahen': ('nahen', 'nah'), 'frischen': ('frischen', 'frisch')}
ADJ_E = {'weiche': ('weichen', 'weich'), 'kühle': ('kühlen', 'kühl'), 'würdige': ('würdigen', 'würdig'), 'sichere': ('sichern', 'sicher'), 'fertige': ('fertigen', 'fertig'), 'gleiche': ('gleichen', 'gleich'), 'nähere': ('nähern', 'nah'),
         'billige': ('billigen', 'billig'), 'dunkle': ('dunkeln', 'dunkel'), 'tolle': ('tollen', 'toll'), 'rege': ('regen', 'rege'), 'verdächtige': ('verdächtigen', 'verdächtig'), 'vornehme': ('vornehmen', 'vornehm'), 'frische': ('frischen', None)}
# verb, adjective; the verb is the usual reading
VERB_EN = {'lieben': ('lieben', 'lieb'), 'reichen': ('reichen', 'reich'), 'schicken': ('schicken', 'schick'), 'starren': ('starren', 'starr'), 'prallen': ('prallen', 'prall'), 'reifen': ('reifen', 'reif'), 'scheuen': ('scheuen', 'scheu'),
           'vornehmen': ('vornehmen', 'vornehm'), 'achten': ('achten', 'acht')}
VERB_E = {'schicke': ('schicken', 'schick'), 'scheue': ('scheuen', 'scheu')}
OWN = _s('liebe spitze regen gehört angehört erlegen besessen verziehen geraten gestanden gereicht wart halt danke bitte lauter heiße heißen lauten reiche schick irre weise gefallen')
FORMS = frozenset(ADJ_EN) | frozenset(ADJ_E) | frozenset(VERB_EN) | frozenset(VERB_E) | OWN
def decide(toks, i, start=None, lines=None):
    raw, s = toks[i][1], toks[i][0]; low = not s[:1].isupper(); caps = len(s) > 1 and s.isupper(); N = len(toks)
    st = start or [False] * N
    a = i
    while a > 0 and not st[a] and i - a < 14: a -= 1
    b = i + 1
    while b < N and not st[b] and b - i < 6: b += 1
    B = [t[1] for t in toks[a:i]]; A = [t[1] for t in toks[i + 1:b]]                  # the words of the sentence before and after
    p = B[-1] if B else ''; p2 = B[-2] if len(B) > 1 else ''; n = A[0] if A else ''; n2 = A[1] if len(A) > 1 else ''
    begin = bool(st[i]); plow = bool(B) and toks[i - 1][0][:1].islower()
    ich = 'ich' in (p, n); en = (lines.get('en') or '').lower() if lines else ''
    def cap(k): return k < b and toks[k][0][:1].isupper()
    noun = cap(i + 1) and n not in ('sie', 'ihr', 'ihnen', 'ihre', 'ihren', 'dir', 'du', 'euch', 'ihrem', 'ihrer')     # a noun right after
    att = noun                                                                       # ... or after one or two adjectives
    k = i + 1
    while not att and k < min(b, i + 4) and not cap(k) and toks[k][1] not in ART and toks[k][1] not in PRON and (_END.search(toks[k][1]) or raw in ADJ_EN and toks[k][1] in ('und', 'aber', 'doch')):
        k += 1; att = cap(k)
    if raw in ADJ_EN or raw in VERB_EN:
        v, adj = (ADJ_EN.get(raw) or VERB_EN.get(raw))
        if caps: return None
        if raw == 'lieben' and n == 'dank': return adj
        if not low:
            if p in ('beim', 'zum', 'das', 'vom') and not att: return v
            if raw in ('lieben', 'reichen'): return adj if (noun if begin else p in ART or p in ('ihr', 'alle')) else v
            return None
        if raw == 'achten': return adj if p in ('der', 'dem', 'den', 'zum', 'zur', 'am', 'im', 'des', 'seinem', 'ihrem', 'meinem', 'deinem') else v
        if p == 'zu': return adj if noun else v
        if raw in ADJ_EN:
            if n in ('wir', 'sie', 'sich', 'uns', 'ihr'): return v
            return adj if p in ART or p in DEG or att and (plow and p not in ('wir', 'sie', 'ihr', 'die') or p in ('es', 'man', 'du', 'er', 'ich', 'statt')) or not B and not A else v      # wo es kühlen Schatten gibt
        between = p == 'und' and bool(_END.search(p2)) and p2 not in PRON and toks[i - 2][0][:1].islower()
        return adj if att and (p in ART or p in DEG or plow and p not in PRON and _END.search(p) and p not in ('bitte', 'dafür', 'wieder', 'immer', 'leider', 'aber', 'oder', 'alle', 'gerne', 'heute', 'einander', 'jene', 'welche') or between) else v
    if raw in ADJ_E:
        v, adj = ADJ_E[raw]
        if caps: return None
        if not low:
            if raw == 'weiche' and not begin: return 'weiche'                         # die Weiche umstellen
            if begin and not att and n and raw != 'frische' and (raw == 'weiche' or n in PRON or n in ART): return v if n not in ('wie',) else adj
            return None if raw == 'frische' or not begin else adj
        if ich and (raw == 'fertige' or not att): return v
        if raw in ('weiche', 'nähere', 'sichere', 'fertige') and not att and p not in ART and p not in DEG and n not in ('und', 'oder', 'aber', 'doch', 'sowie') and B: return v
        return adj
    if raw in VERB_E:
        v, adj = VERB_E[raw]
        if caps: return None
        if not low: return adj if begin and noun and n != 'pokémon' and not toks[i + 1][2] else v if begin else None
        if ich: return v
        return adj if (att and p != 'und') or raw == 'scheue' and (p in ART or p in DEG) else v
    if raw == 'liebe':                                                # ich liebe Pokémon; liebe Zuschauer; die Liebe
        if att and re.search(r'\bdear', en): return 'lieb'
        if caps: return 'lieben' if ich else 'liebe'
        if not low: return 'lieb' if begin and noun else 'liebe'
        if ich: return 'lieben'
        if att:
            if p in ART or p in ('du', 'ihr', 'hallo', 'hey', 'ganz', 'viele', 'oh', 'ach') or n in ('grüße', 'zeit', 'güte', 'zuschauer', 'leute', 'freunde', 'kinder'): return 'lieb'
            return 'lieben' if 'ich' in B or 'es' in (p, n) else 'lieb'
        return 'liebe' if p in ART and not A and p not in ('das', 'die') else 'lieben'
    if raw == 'spitze':                                               # spitze Zähne; das war spitze; die Spitze
        if caps: return None
        return 'spitz' if att and p not in _s('total echt absolut einfach ist sind war bist bin sieht aus wäre') and (low or begin) else 'spitze'
    if raw == 'regen': return 'rege' if low and att and (p in ART or p in DEG) else 'regen'      # in regem, dank deiner regen Nutzung; der Regen; sich regen
    if raw == 'gehört':                                               # hast du gehört; das gehört mir
        if n in HAB or n in ('und', 'gehört') and n2 in HAB or n in ('werden', 'wird', 'wurde', 'wurden', 'worden') or n == 'zu' and n2 == 'haben': return 'hören'
        if p in HAB and len(B) > 2 and re.match(r'(?:ge|ver|be|er|ent|zer|miss)\w+(?:t|en)$', p2) and p2 not in ('gegen', 'gern', 'ernst', 'berg'): return 'gehören'      # wenn wir verloren haben, gehört der Sieg dir
        h = [k for k, w in enumerate(B) if w in HAB or w.endswith(('-hast', '-habe', '-hab'))]
        if h:
            seg = B[h[-1] + 1:]
            for k, w in enumerate(seg):
                if w in DAT and (k == 0 or seg[k - 1] not in PREP) and not {'ich', 'du', 'wir'} & set(B[max(0, h[-1] - 2):]): return 'gehören'
            if {'zu', 'zum', 'zur'} & set(seg[-4:]) and not {'von', 'davon', 'mal', 'ich', 'du', 'wir', 'ihr'} & set(B[max(0, h[-1] - 2):]): return 'gehören'
            return 'hören'
        dat = any(w in DAT and (k == 0 or B[k - 1] not in PREP) for k, w in enumerate(B))
        if not A and not dat and not {'zu', 'zum', 'zur', 'dass', 'wem', 'sich'} & set(B) and ({'nie', 'nichts', 'davon', 'vom', 'auch'} & set(B) or 'von' in B and {'schon', 'mal'} & set(B) or set(B) <= _s('schon noch mal was je gerade hey oh na und aber so gut richtig nicht etwas bereits eben ihr du nee nö ja')): return 'hören'
        return 'hören' if not B and (not A or n in ('von', 'dass', 'ob')) else 'gehören'
    if raw == 'angehört':                                             # sich etwas angehört; dem Typ Feuer angehört
        own = any(w in _s('dem einem einer derselben denselben diesem welchem welcher keinem') or w in ('der', 'den') and k + 1 < len(B) and B[k + 1] in ('typen', 'art', 'galaktik-expedition', 'gruppe', 'organisation', 'familie') for k, w in enumerate(B))
        ref = any(w in ('sich', 'mir', 'uns', 'euch', 'dir') and (k == 0 or B[k - 1] not in PREP) for k, w in enumerate(B)) or p == 'mit'
        return 'angehören' if own and not ref else 'anhören'
    if raw == 'erlegen': return 'erlegen' if not low or p == 'zu' or {'beute', 'feinde', 'gegner', 'tiere', 'pokémon'} & set(B[-5:]) and p not in ('schon', 'früh') else 'erliegen'
    if raw == 'besessen': return 'besitzen' if n in HAB or set(B) & HAB and not set(B) & SEIN else 'besessen'
    if raw == 'verziehen': return 'verziehen' if p == 'zu' or {'dich', 'mich', 'sich', 'uns'} & set(B[-6:]) and not {'sei', 'wird', 'wurde'} & set(B) else 'verzeihen'
    if raw == 'geraten':                                              # richtig geraten, ihm dazu geraten; in Seenot geraten
        if p in ('richtig', 'falsch', 'halb', 'dazu', 'nur') or p == 'gut' and 'nur' in B: return 'raten'
        return 'raten' if plow and set(B[-7:]) & HAB and not set(B) & SEIN and n not in SEIN else 'geraten'
    if raw == 'gestanden': return 'gestehen' if p == 'offen' or {'liebe', 'gefühle', 'verbrechen', 'schuld'} & set(B[-3:]) else 'stehen'
    if raw == 'gereicht': return 'gereichen' if n in PRON and {'zu', 'zur'} & set(A) else 'reichen'
    if raw == 'wart': return 'warten' if n in ('s', 'mal', 'ma', 'ab') or p == 'ich' or n == 'doch' and 'ihr' not in B[-3:] or not B and not A else 'sein'
    if raw == 'halt':                                                 # halt dich fest, halt die Klappe; das ist halt so; Halt!
        obj = n in ('dich', 'euch', 'mich') or n in ('die', 'den', 'deine', 'deinen', 'dein', 'das', 'ihn', 'mir', 'es', 'sie') and (begin or p in ('jetzt', 'und', 'also', 'bitte', 'so', 'ja', 'los', 'komm', 'aber', 'dann'))
        verb = begin and n in _s('unbedingt lieber bloß schön still an durch drauf mal ein du einfach gut ja nur weiter fest bitte')
        first = n == 'ich' and not begin or p == 'ich' and not p2
        own = p in _s('ist bin bist sind war hab habe hast hat haben muss musst kann kannst will willst werd werde wird man soll macht machen geh mach')
        return 'halten' if (obj or verb or first or {'klappe', 'mund', 'rand', 'ohren', 'schnabel', 'luft'} & set(A[:5])) and not own else 'halt'
    if raw == 'danke': return 'danken' if low and ich else None
    if raw == 'bitte': return 'bitten' if low and (p == 'ich' and n in _s('dich euch sie ihn ihnen um alle vielmals drum darum meinen meine inständig hiermit tausendmal also dieses diese') and p2 not in _s('darf kann könnte dürfte soll sollte muss hätte würde möchte') or n == 'ich' and n2 in _s('um dich euch sie ihn alle vielmals')) else None
    if raw == 'lauter':                                               # vor lauter Freude, lauter Bücher; immer lauter, ein lauter Knall
        if p in ('vor', 'mit', 'aus', 'von', 'um') and n not in ('stimme', 'musik', 'und'): return 'lauter'
        return 'laut' if not A or n in ('als', 'damit', 'und', 'werden', 'wird', 'zu', 'geworden', 'sein') or p in _s('immer noch viel etwas oft ein sein mal kein bisschen umso desto du ihr stimme ihn einem') else 'lauter'
    r = lambda j: toks[j][1] if 0 <= j < N else ''
    nstart = bool(st[i + 1]) if i + 1 < N else True; nxt = cap(i + 1)
    if raw == 'heiße': return 'heißen' if 'ich' in (r(i - 1), r(i + 1)) else 'heiß'
    if raw == 'heißen':                                              # die heißen Quellen, Heißen Dank; wie soll es heißen, wir heißen Max
        if n in ('sie', 'wir', 'ihr') and (begin or low): return 'heißen'
        if not low and not caps: return 'heiß' if nxt or not begin else 'heißen'
        return 'heiß' if nxt and p not in ('sie', 'wir', 'ihr', 'willkommen', 'so', 'sollen', 'können') or n and not nxt and re.search(r'(?:en|es|e)$', n) and p in ('einen', 'der', 'die', 'den', 'dem', 'im', 'mit', 'am') else 'heißen'
    if raw == 'lauten': return 'laut' if not low or nxt and p not in ('wie', 'so', 'sie', 'folgendermaßen', 'nun', 'hier') and p else 'lauten'       # einen lauten Schrei; wie lauten eure Antworten
    if raw == 'reiche':                                              # eine reiche Ernte; ich reiche dir; es reiche nicht aus
        return 'reichen' if low and (p == 'ich' or n == 'nicht' or n in ('ich', 'dir', 'mir', 'ihr', 'ihm', 'ihnen', 'euch', 'uns', 'meine', 'mein', 'meinen', 'die', 'das', 'den') and not nxt) else 'reich'
    if raw == 'schick':                                              # ich schick dir, Schick ein Pokémon; sehr schick
        return 'schicken' if p == 'ich' or n == 'ich' or n in ('mir', 'mich', 'dir', 'dich', 'ihn', 'ein', 'eine', 'einen', 'uns', 'euch', 'dein', 'deine', 'deinen') or begin and n in ('es', 'sie', 'das', 'die', 'den') else 'schick'
    if raw == 'irre':                                                # wenn ich mich nicht irre; irre gut, in die Irre
        return 'irren' if low and ('ich' in (r(i - 1), r(i - 2), r(i - 3), r(i - 4)) and 'mich' in (r(i - 1), r(i - 2), r(i - 3)) or n in ('ich', 'mich') or p == 'ich') else 'irre'
    if raw == 'gefallen':                                            # sind gefallen, in Ungnade gefallen; das hat mir gefallen
        before = {r(j) for j in range(max(0, i - 7), i)}; S = SEIN - {'seid', 'is', 'isses', 'wart'}; H = HAB & _s('hat haben hatte hatten habe hast habt hätte hätten')
        if low and not en: return 'fallen' if n in S or p in ('ungnade', 'ohnmacht', 'tief', 'schwer', 'opfer') or before & S and not before & H else 'gefallen'
        if low and before & S and not before & H and p in ('himmel', 'boden', 'kopf', 'ungnade', 'ohnmacht'): return 'fallen'
        return 'fallen' if low and re.search(r'\b(?:fell|fall(?:s|en|ing)?|dropp?(?:ed|s)?|collapsed)\b', en) else 'gefallen'
    if raw == 'weise': return ('weisen' if r(i - 1) == 'ich' or r(i + 1) in ('dich', 'sie', 'ihn', 'euch', 'darauf') else 'weise') if low else 'weise'
    return None
