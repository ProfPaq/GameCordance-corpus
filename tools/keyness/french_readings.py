"""French spellings that are a verb form and a noun or an adjective as well: which one is it here? (new, 12-27; steps 1.4 and 1.8 of
drafts/proposed-method.md)

porte is a door or a form of porter, sens a sense or a form of sentir, continue a form of continuer or the feminine of continu. With one
dictionary form per spelling "il porte" was counted under the door and "le compte" under compter: variants of one word counted apart,
which the user asked to have repaired (12-26: "similar to words of the same lemma being counted separately").
reading() answers 'n', 'a' or 'v' from the words beside the spelling:
  noun        after an article, possessive, number or preposition (la porte, sans cesse), also with an adjective between (une lourde
              charge); after a verb (rendre visite, avoir envie); with a capital inside a sentence (Pokémon Plante, Dame Violine);
  verb        after je, tu, il, qui, ne, se ..., also with le, la, les, lui between (il la porte); after le or la when the gender does not fit
              (le porte); after a noun or a name (le lanceur attaque); at the start of a sentence before an object (Ferme les yeux);
  adjective   after être, très, plus ...; after a noun when no object follows (la gorge sèche).
Forms in -es (portes) are verbs only with tu, forms in -ons (savons) only with nous. Where nothing decides, the reading that the deciding
contexts show most often. Participles that are nouns as well (permis, partie, mise): the verb after avoir and être, after the noun it belongs to (un roman écrit par), and
before par; the noun after an article, a preposition, an adjective, and in faire partie, avoir vue sur.
marks() says what stands between a word and the one before it; without it the rules still work, but take the word across a full stop for a neighbour.
Data: inputs/readings_fr.tsv (the spellings, their dictionary forms, usual reading), inputs/word_classes_fr.tsv.gz (what the words beside
them can be; from Lefff, Sagot 2010, LGPL-LR). Both are written by word_forms/readings_fr.py. Tested on three samples of game lines read by hand
(README, "French nouns and verbs")."""
import os, re, csv, gzip, sys
def _s(x): return frozenset(x.split())
DET_M = _s('un du au ce cet quel aucun nul certain'); DET_F = _s('une cette sa ma ta quelle aucune nulle certaine')
DET_P = _s('des aux ces ses mes tes nos vos leurs quels quelles quelques plusieurs certains certaines divers diverses deux trois quatre cinq six sept huit neuf dix vingt cent cents mille tous toutes')
DET_S = _s('son mon ton notre votre not vot chaque quelque tout toute')
DET = DET_M | DET_F | DET_P | DET_S
CLIT = _s('le la l les leur')
SUBJ = _s('je j tu t il elle on ils elles ça cela ceci qui ne n me m te se s y nous vous lui i')
SUBJ2 = SUBJ | _s('quiconque personne rien chacun chacune quelqu')
PREP = _s('de d à sans par sur sous avec pour contre dans entre vers dès selon malgré depuis pendant après avant chez hors via outre durant comme')
ADJ = _s('''grand grande grands grandes petit petite petits petites p'tit p'tite tit tite bon bonne bons bonnes mauvais mauvaise mauvaises beau bel belle beaux belles nouveau nouvel nouvelle nouveaux nouvelles vieux vieil vieille vieilles jeune jeunes gros grosse grosses long longue longs longues
premier première premiers premières deuxième troisième quatrième cinquième sixième second seconde dernier dernière derniers dernières prochain prochaine prochains prochaines autre autres même mêmes seul seule seuls seules vrai vraie vrais vraies véritable véritables simple simples plein pleine pleins pleines
haut haute hauts hautes bas basse basses fort forte forts fortes énorme énormes puissant puissante puissants puissantes terrible terribles immense immenses double excellent excellente excellents excellentes sacré sacrée sacrés sacrées superbe superbes magnifique magnifiques court courte courts courtes lourd lourde lourds lourdes
léger légère légers légères fameux fameuse célèbre célèbres ancien ancienne anciens anciennes propre propres moindre moindres meilleur meilleure meilleurs meilleures pire pires incroyable incroyables parfait parfaite tel telle tels telles faux fausse fausses doux douce rude rudes brusque brusques violent violente violents violentes
rapide rapides intense intenses mini maxi super méga juste drôle joli jolie jolis jolies sale sales pauvre pauvres étrange étranges formidable redoutable redoutables précieux précieuse précieuses unique uniques gigantesque gigantesques merveilleux merveilleuse mystérieux mystérieuse futur future ultime ultimes nombreux nombreuses légendaire
sincère sincères large larges fantastique fantastiques splendide splendides misérable misérables moyen moyenne moyens moyennes agréable agréables adorable adorables affreux affreuse horrible horribles profond profonde profonds profondes vaste vastes épais épaisse épaisses mince minces fin fine fins fines noble nobles cher chère chers chères
brave gentil gentille stupide stupides maudit maudite fichu fichue satané satanée plat plate plats plates triste tristes étonnant étonnante extraordinaire extraordinaires impressionnant impressionnante remarquable remarquables spectaculaire féroce féroces bref brève modeste modique différents différentes principal principale principaux principales
minuscule minuscules brillant brillante charmant charmante délicieux délicieuse délicieuses rare rares riche riches possible possibles réel réelle pur pure purs pures vilain vilaine sombre sombres léger demi seconde grandiose adorable savant savante minable minables coquet coquette subtil subtile habile sublime curieux curieuse singulier singulière lointain lointaine''')
BEFORE_ONLY = _s('petit petite petits petites grand grande grands grandes bon bonne bons bonnes mauvais mauvaise beau bel belle beaux belles nouveau nouvel nouvelle nouveaux nouvelles vieux vieil vieille jeune jeunes gros grosse long longue premier première deuxième troisième dernier dernière prochain prochaine autre autres simple simples double demi mini super méga maxi haute haut basse bas pleine plein bref brève joli jolie vrai vraie')
DEGREE = _s('très si plus trop aussi assez vraiment moins tellement bien super hyper plutôt peu particulièrement pas tout toute même grave carrément vachement')
THEN = _s('alors donc puis ensuite maintenant ici là aujourd hui soudain parfois aussitôt')
ADV = _s('pas plus bien jamais déjà enfin toujours vraiment encore rien trop beaucoup presque aussi juste finalement complètement même mal tous toutes tout ensuite souvent longtemps peut-être tellement assez également parfaitement totalement simplement bientôt soudainement il elle je tu ils elles on nous vous donc')
ETRE = _s('suis es est sommes êtes sont étais était étions étiez étaient serai seras sera serons serez seront serais serait seraient sois soit soient soyez être été fut semble semblent paraît parait reste devient deviens devenir devenu devenue rend rends rendre')
AUX = _s('ai as a avons avez ont avais avait avions aviez avaient aurai auras aura aurons aurez auront aurais aurait auraient aie aies ait ayons ayez aient avoir ayant')
VERBS = _s('fait dit font faites faut veut peut doit va vont met mis prend pris')
OBJD = _s('le la l les un une des son sa ses mon ma mes ton ta tes notre nos votre vos leur leurs ce cet cette ces ça cela moi toi chaque quelques plusieurs tout tous toute toutes deux trois quatre celui celle ceux celles')
PREPV = _s('à au aux en sur avec par dans vers contre pour sans comme')
OBJV = OBJD - {'des'} | PREPV | _s('y jusqu bien pas donc plus vite toujours encore que qu si nous vous ici là droit quand lorsqu lorsque dessus dessous autour rapidement')
APPOSED = {('temps', 'limite'), ('date', 'limite'), ('dates', 'limite'), ('heure', 'limite'), ('âge', 'limite'), ('vitesse', 'limite'), ('cas', 'limite'), ('question', 'piège'), ('capacité', 'piège'), ('capacités', 'piège'), ('questions', 'piège'), ('écran', 'titre'), ('poids', 'plume'), ('fin', 'fond'), ('m', 'dame'), ('invité', 'surprise'), ('invités', 'surprise'), ('invités', 'surprises'), ('forfait', 'coupe'),
           ('menu', 'entrée'), ('mode', 'combat'), ('blanc', 'neige'), ('blanche', 'neige')}
# nouns in a fixed phrase, by the word before them: tenir compte, tirer parti, prendre part, porter atteinte, laisser libre cours, en bonne et due forme
_TENIR = _s('tenir tiens tient tenons tenez tiennent tenais tenait tenaient tenu tenue tenus tenant tienne tiennes tiendrai tiendra tiendrez tiendrons tiendront tiendrait '
            'rendre rends rend rendons rendez rendent rendais rendait rendaient rendu rendue rendus rendues rendant rende rendes rendra rendrai rendras rendrez rendront rendrait')
FIXED = {'compte': _TENIR, 'parti': _s('tirer tire tires tirent tirez tirons tirait tirant tiré tirera tireras tirerait meilleur'), 'atteinte': _s('porter porte portent portez portait portant porté'),
         'part': _s('prendre prenant prends prend prennent prenez prenons prenait prenne prennes pris prise'), 'cours': _s('libre'), 'figure': _s('pâle'), 'forme': _s('due'), 'envie': _s('donné'), 'méprise': _s('eu')}
# adjectives that stand before their noun (un chouette combat, de futurs combats); they are nouns as well, or rare
QUAL = _s('''chouette chouettes faible faibles fidèle fidèles précédent précédente précédents précédentes futur future futurs futures élégant élégante élégants élégantes fol folle folles heureux heureuse heureuses
généreux généreuse ardent ardente ardents ardentes dur durs rude rudes cruel cruelle cruels cruelles amère lumineuse périlleuse périlleuses difficiles formidables brûlants brûlantes admirable admirables extra
libre éventuel éventuelle éventuels éventuelles exceptionnel exceptionnelle multiples innombrables''')
LASTS = _s('dernier dernière derniers dernières premier première premiers premières autre autres même mêmes seul seule vieux vieille jeune jeunes plat')          # ce dernier attaque: a subject of its own
NAMED = _s('appelé appelée appelés appelées nommé nommée baptisé baptisée intitulé intitulée')
LINKV = _s('au aux avec sans sur par en pendant avant lors dans contre désormais beaucoup quiconque si à vers jusqu parfois souvent toujours longtemps rapidement frénétiquement')
HERE = os.path.dirname(os.path.abspath(__file__))
_NONE = {'n': frozenset(), 'a': frozenset(), 'v': frozenset(), 'k': False, 'W': False}
_IC = {}
def _load():
    """inputs/word_classes_fr.tsv.gz: word, tags as a noun, as an adjective, as a finite verb form (Lefff), participle, infinitive;
    inputs/readings_fr.tsv: the spellings with two readings"""
    with gzip.open(os.path.join(HERE, 'inputs', 'word_classes_fr.tsv.gz'), 'rt', encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            x = lambda k: frozenset('' if t == '-' else t for t in r[k].split(',')) if r[k] else frozenset()
            _IC[sys.intern(r['word'])] = {'n': x('noun'), 'a': x('adjective'), 'v': x('verb'), 'k': bool(r['participle']), 'W': bool(r['infinitive'])}
    with open(os.path.join(HERE, 'inputs', 'readings_fr.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['usual']: DFLT[r['form']] = r['usual']; SHARE[r['form']] = float(r['verb_share'])
            (FORMS if r['applied'] == 'yes' else RARE)[r['form']] = {'n': r['noun'], 'a': r['adjective'], 'v': r['verb']}
    for w in NOT_RARE: RARE.pop(w, None)
DFLT, SHARE, FORMS, RARE = {}, {}, {}, {}      # the usual reading; the verb's share in the contexts that decide; form -> dictionary form per reading; the same for rare()
NOT_RARE = _s('cuite cuites peigne peignes sus estes transit')      # cuite is a form of cuire, peigne of peindre as well; sus aux voleurs; sic transit
def info(w): return _IC.get(w, _NONE)
def prev(toks, mark, i): return toks[i - 1][1] if i > 0 and not mark[i] else ''
def fits(G, d):
    """may a noun or adjective with these tags stand after the determiner d?"""
    if not G: return False
    if d == 'le' or d in DET_M: return any('f' not in g and 'p' not in g for g in G)
    if d == 'la' or d in DET_F: return any('m' not in g and 'p' not in g for g in G)
    if d == 'les' or d in DET_P: return any('p' in g or 's' not in g for g in G)
    if d in ('l', 'leur') or d in DET_S: return any('p' not in g for g in G)
    return True
def before_noun(p, p2):
    """an adjective that stands before its noun: grand, septième; chouette, faible only after a determiner or de, or at the start"""
    return p in ADJ or len(p) > 5 and p.endswith(('ième', 'ièmes')) or p in QUAL and (p2 in DET or p2 in PREP or p2 in ('', 'le', 'la', 'les', 'l', 'et', 'ô'))
def said(toks, mark, i):
    """does the clause before i hold a verb of its own (Il recule et attaque avec ...)?"""
    j = i - 1
    while j >= 0:
        w = toks[j][1]; e = info(w)
        if w in ETRE or w in AUX or w in VERBS or third(e['v']) and not e['n'] and not e['a']: return True
        if mark[j] >= 2: return False
        j -= 1
    return False
def third(V): return any('3' in t or t.startswith('Y') and '1' not in t for t in V)
def second_only(V): return bool(V) and not any('1' in t or '3' in t or t.startswith('Y') for t in V)
def first_only(V): return bool(V) and all('1' in t and 'p' in t for t in V)
def cls(toks, mark, j, depth):
    """the word at j as a neighbour on the left: noun, name, verb, part, adj, nadj, adv, other"""
    s, w = toks[j][0], toks[j][1]
    if w in AUX or w in ETRE or w in VERBS and prev(toks, mark, j) not in DET | {'le', 'l'}: return 'verb'
    if '-' in w and w.split('-')[-1] in ('moi', 'toi', 'le', 'la', 'les', 'lui', 'nous', 'vous', 'leur', 'je', 'tu', 'il', 'elle', 'on', 'ils', 'elles', 'ce', 'en', 'y') and (lambda e: e['v'] or e['W'])(info(w.split('-')[0])): return 'verb'
    if w in ADV or w.endswith('ment') and not info(w)['n']: return 'adv'
    if s[:1].isupper() and not mark[j] and not s.isupper() or w not in _IC and len(w) > 2: return 'name'
    e = info(w); N, V, A, K = bool(e['n']), bool(e['v']), bool(e['a']), bool(e['k'])
    if N and V:
        r = reading(w, toks, j, mark, depth + 1) if depth < 3 else None
        return {'n': 'noun', 'v': 'verb', 'a': 'adj'}.get(r, 'noun')
    if N and not K: return 'nadj' if A else 'noun'
    if V or e['W']: return 'verb'
    if K: return 'part'
    if A: return 'adj'
    return 'noun' if N else 'other'
_ORDINAL = re.compile(r'(?!(?:Le|Ce)$)[IVXLC]+(?:e|è?me|er|re)$')        # la IIIe partie; on the spelling as written (le, ce, ville, livre are no numerals)
def ordinal(toks, mark, i): return i > 0 and not mark[i] and bool(_ORDINAL.match(toks[i - 1][0]))
BARE = _s('partie prise vue portée surprise tenue entrée marché mise couvert')      # faire partie, avoir vue sur, à portée: nouns without an article
STAY = _s('mort morte morts mortes passé marié mariée mariés écrits chéris')               # l'an passé, feuilles mortes: the adjective, not the verb
FAIRE = _s('faire fais fait faisons faites font faisais faisait faisaient faisions fit firent fera feras ferai ferez feront ferait feraient fasse fasses fassent faisant')
def participle(raw, toks, i, mark, e, d, depth):
    """permis, écrit, partie, vue: the noun, or a form of the verb"""
    p = prev(toks, mark, i); p2 = prev(toks, mark, i - 1) if p else ''; n = len(toks)
    nx = toks[i + 1][1] if i + 1 < n and not mark[i + 1] else ''
    G = e['n'] or e['a']
    if mark[i] == 3 or ordinal(toks, mark, i): return 'n'
    if raw in ('partie', 'parties') and p not in DET and any(toks[j][1] in FAIRE and not any(mark[j + 1:i + 1]) for j in range(max(0, i - 4), i)): return 'n'      # fait aussi partie
    j, k = i - 1, 0
    while j >= 0 and k < 3 and not mark[j + 1] and toks[j][1] in ADV and toks[j][1] not in AUX | ETRE: j -= 1; k += 1
    if j >= 0 and p and not any(mark[j + 1:i + 1]) and toks[j][1] in AUX | ETRE: return 'v'
    if p == 'comme' and raw in ('promis', 'dit', 'convenu', 'prévu'): return 'v'
    if raw == 'couvert' and nx in ('de', 'd', 'par') and p not in DET and p not in ('le', 'à'): return 'v'
    if p in ('d', 'de') and (p2 in ('a', 'avait', 'quelque', 'chose', 'rien') or p2 == 'plus' and nx == ''): return 'v'
    if p == 'en' and p2 in SUBJ: return 'v'
    if p in PREP or p == 'en': return 'n'
    if p in CLIT or p in DET:
        q = prev(toks, mark, i - 1)
        if p in CLIT and q in SUBJ - {'nous', 'vous', 'elle', 'elles', 'lui'}: return 'v'
        return 'n' if fits(G, p) else 'v'
    if p in ADJ:
        j = i - 1
        while j > 0 and not mark[j] and toks[j - 1][1] in ADJ | DEGREE: j -= 1
        q = prev(toks, mark, j)
        if q in DET or q in CLIT or q in PREP or not q: return 'n'
        return 'v' if nx == 'par' else 'n' if d != 'v' else 'v'
    if p in SUBJ: return 'v'
    if nx == 'par': return 'v'
    if mark[i] == 1 and (nx in PREP or nx in ('du', 'des', 'au', 'aux', 'en')): return 'v'          # ..., mêlée de couplets
    if p in ('et', 'ou') and p2 and cls(toks, mark, i - 2, depth) == 'part': return 'v'
    if not p or p in ('et', 'ou', 'mais', 'ni', 'puis', 'que', 'qu', 'si', 'quand'): return d
    j = i - 1
    while j > 0 and not mark[j] and cls(toks, mark, j, 3) == 'adv': j -= 1
    c = cls(toks, mark, j, depth)
    if c in ('adj', 'nadj') and j == i - 1 and (p2 in DET or p2 in CLIT or p2 in PREP) and fits(G, p2): return 'n'      # une écrasante défaite
    if c in ('noun', 'name', 'adj', 'part', 'nadj', 'adv'): return 'n' if raw in STAY and not (raw in ('passé', 'écrits') and (nx in PREP or nx in ('en', 'au', 'aux', 'du', 'ensemble', 'loin'))) else 'v'
    if c == 'verb': return 'n' if raw in BARE or raw in STAY else 'v' if d == 'v' else d
    return d
def reading(raw, toks, i, mark, depth=0):
    e = info(raw); G, A, V = e['n'], e['a'], e['v']; n = len(toks)
    s = toks[i][0]; p = prev(toks, mark, i); p2 = prev(toks, mark, i - 1) if p else ''
    nx = toks[i + 1][1] if i + 1 < n and not mark[i + 1] else ''
    d = DFLT.get(raw); sh = SHARE.get(raw, 0)
    noun = 'n' if G else 'a'
    verb_ok = third(V)
    if mark[i] == 3 and G: return 'n'                                             # after a number: 5 minutes
    if (p, raw) in APPOSED or p in FIXED.get(raw, ()) or p in NAMED and G and not mark[i]: return 'n'
    if p == raw: return reading(raw, toks, i - 1, mark, depth + 1) if depth < 4 else d
    if e['k']: return participle(raw, toks, i, mark, e, d, depth)
    if first_only(V):                                                             # rayons, savons, avions: the verb with nous only
        return 'v' if p in ('nous', 'ne', 'n', 'moi') or not p and nx in OBJD and d == 'v' or any(toks[j][1] == 'nous' for j in range(max(0, i - 6), i)) and p not in DET and p not in PREP and p not in ADJ and p not in ('les', 'leurs') else noun
    if second_only(V) and p not in SUBJ and p not in CLIT and p != 'en':          # portes, places: the verb with tu only
        return 'v' if any(toks[j][1] in ('tu', 't') for j in range(max(0, i - 8), i)) and not (p in DET or p in PREP or p in ADJ) and (p in ('et', 'ou') or nx in OBJD) else noun
    if raw in ('envie', 'limite') and p in DEGREE | {'grave', 'super'}: return 'n'              # j'ai très envie, un peu limite
    if raw in ('dure', 'durent', 'dura') and i + 1 < n and mark[i + 1] == 3: return 'v'         # dure 5 minutes
    if raw == 'dure' and nx in ('au', 'comme') and p not in SUBJ: return 'a'
    if raw == 'cloche' and p == 'chose': return 'v'
    if p == 'un' and p2 == 'quelqu' and verb_ok: return 'v'                       # quelqu'un porte
    if p == 'te' and p2 == 'c': p, p2 = 'cette', ''                               # c'te porte
    if raw == 'continue' and nx in ('de', 'd', 'à') and i + 2 < n and (info(toks[i + 2][1])['W'] or toks[i + 2][1] in ('me', 'm', 'te', 't', 'se', 's', 'nous', 'vous', 'y', 'le', 'la', 'les')): return 'v'
    if raw in ('prête', 'prêtes') and nx in ('à', 'pour') and p not in SUBJ and p not in CLIT: return 'a'
    if raw in ('présente', 'présentes') and p and nx in ('dans', 'en', 'sur', 'parmi', 'chez', 'à', 'au', 'aux') and p not in SUBJ and p not in CLIT and not toks[i - 1][0][:1].isupper(): return 'a'      # l'eau présente dans l'air
    if raw == 'aide' and p == 'l' and p2 != 'de' and nx == 'à' and i + 2 < n and info(toks[i + 2][1])['W']: return 'v'      # sa queue l'aide à nager
    if p == 'fort' and A and nx not in OBJD: return 'a'
    if raw == 'apparente': return 'v' if p in ('s', 'se', 'm', 'me', 't', 'te') else 'a'
    if A and nx and nx not in OBJD and p not in SUBJ and p not in CLIT and raw in ('court', 'courts', 'double', 'doubles', 'célèbre', 'célèbres', 'brave', 'braves') and info(nx)['n'] and not info(nx)['v'] | info(nx)['a'] and nx not in PREP: return 'a'
    if G and ordinal(toks, mark, i): return 'n'
    if A and p in ETRE | DEGREE and not (p in DEGREE and nx in OBJD and p2 not in ETRE): return 'a'
    if d != 'a' and (not p or p in ('et', 'ou', 'mais', 'puis') or p in THEN) and nx in ('de', 'd') and verb_ok and i + 2 < n and not mark[i + 2]:
        q = toks[i + 2][1]; eq = info(q)
        if q in ('me', 'm', 'te', 't', 'se', 's', 'ne', 'n', 'nous', 'vous', 'y') or eq['W'] and not eq['n']: return 'v'
    if p and s[:1].isupper() and not s.isupper() and len(s) > 1: return noun      # a capital inside a sentence: a name
    if not p:
        if nx in PREPV and d: return d
        if nx in OBJV: return 'v' if verb_ok else noun
        if G and nx and sh < .7 and raw not in ('reste', 'restes', 'demeure', 'tombe') and (nx in ('de', 'd', 'du', 'des') or info(nx)['a'] and not info(nx)['n'] and not info(nx)['v']): return 'n'      # Élève de l'académie, Balade irlandaise
        return 'v' if d == 'n' and sh >= .35 and verb_ok and nx not in ('de', 'd', 'du', 'des') else d      # Avance, s'il te plaît
    if p in CLIT:
        j = i - 1
        while j > 0 and not mark[j] and toks[j - 1][1] in CLIT: j -= 1
        q = prev(toks, mark, j)
        if q in ('ça', 'cela', 'ceci') and fits(G, p) and prev(toks, mark, j - 1) in ('est', 'c', 'était', 'sera', 'serait', 'appelle', 'appeler', 'appelles', 'appelait'): return 'n'      # c'est ça le sens de la vie
        if q in ('nous', 'vous', 'elle', 'elles', 'lui') and j > 0 and prev(toks, mark, j - 1) in PREP and d != 'v': q = ''
        if q in SUBJ2 or j < i - 1: return 'v'
        if q in ('et', 'puis') and sh >= .9 and nx: return 'v'
        if not G: return 'a' if d == 'a' and fits(A, p) or raw == 'tienne' else 'v'
        if not fits(G, p) and s.isupper() and len(s) > 1 and j == i - 1 and mark[j] == 2: return noun      # LE MARCHE AUX CT: an article, and capitals without accents
        if not fits(G, p): return 'a' if A and fits(A, p) and nx and raw != 'classe' else 'v'
        if p == 'leur' and p2 == 'tout': return 'n'
        if p == 'leur' and nx in OBJD and d == 'v': return 'v'
        return 'n'
    if p == 'en': return 'v' if (p2 in SUBJ or p2 in CLIT) and not (d == 'n' and p2 in ('ça', 'cela', 'ceci')) else noun
    if p in SUBJ:
        if p in ('nous', 'vous', 'elle', 'elles', 'lui') and p2 in PREP and p2 != 'comme': return 'v' if p2 in ('d', 'entre', 'parmi') and verb_ok and nx and p == 'elles' else d
        return 'v'
    if p in ('tout', 'toute', 'tous', 'toutes') and (nx in OBJD or d == 'v' and p == 'tout'): return 'v'
    if p in DET or p in PREP:
        if p in DET and not fits(G, p): return 'a' if A and fits(A, p) else 'v' if verb_ok else noun
        return noun
    if before_noun(p, p2):
        j = i - 1
        while j > 0 and not mark[j] and toks[j - 1][1] in ADJ | DEGREE: j -= 1
        q = prev(toks, mark, j)
        if d == 'v' and nx in OBJD and (p in LASTS or raw == 'reste' or not (q in DET or q in ('le', 'la', 'les', 'l')) or not fits(G, q)): return 'v'
        if q in DET | {'le', 'la', 'les'} and not fits(G, q) and not fits(A, q): return 'v'
        if p not in BEFORE_ONLY and q and q not in DET and q not in CLIT and q not in PREP and q not in AUX and q not in ETRE and q not in ('en', 'et', 'ou') and verb_ok and (cls(toks, mark, j - 1, depth) in ('noun', 'name') or cls(toks, mark, j - 1, depth) in ('part', 'adj', 'nadj') and j > 1 and not mark[j - 1] and cls(toks, mark, j - 2, depth) in ('noun', 'name')): return 'v'
        return noun
    if p == 'moi': return 'v' if verb_ok and d == 'v' else noun
    if p == 'ni': return noun if nx not in OBJD else 'v'
    if p in ('et', 'mais', 'puis') and G and d == 'n' and verb_ok and nx and p2 not in ('lieu', 'ciel') and not (s[:1].isupper() and not s.isupper()):
        y = toks[i + 2][1] if i + 2 < n and not mark[i + 2] else ''
        if (nx in LINKV or nx == 'de' and y in ('ses', 'son', 'sa', 'tout', 'toute', 'toutes', 'temps') or info(nx)['W'] and not info(nx)['n'] or nx in ('t', 'm', 's') and info(y)['W']
            or raw in ('demeure', 'reste')) and said(toks, mark, i - 1): return 'v'
    if p in ('et', 'mais', 'puis') and raw == 'court' and nx in ('partout', 'vite', 'très', 'vers', 'dans', 'sans', 'après', 'à', 'sur', 'autour'): return 'v'
    if p in ('et', 'ou', 'mais', 'puis'):
        if A and nx not in OBJD and p in ('et', 'ou', 'mais') and p2 and (p2 in ADJ or info(p2)['a'] and not info(p2)['v']): return 'a'
        if nx in OBJD: return 'v' if verb_ok else noun
        return 'v' if verb_ok and (d == 'v' or sh >= .2 and nx) else noun if not A else d or 'a'
    if p == 'que' and G and (p2 == 'tant' or p2 in ETRE): return 'n'                 # en tant que forme évoluée; n'est que ruine de l'âme
    if p in ('que', 'qu', 'où', 'dont'): return 'v' if verb_ok and (nx or d == 'v') else noun
    if p in ('quand', 'si', 'lorsque', 'comme', 'car', 'puisque'): return noun if d != 'v' else 'v'
    if p in THEN: return 'v' if verb_ok else noun
    j = i - 1                                                                     # adverbs: on to the word before them
    while j > 0 and cls(toks, mark, j, 3) == 'adv' and not mark[j]: j -= 1
    c = cls(toks, mark, j, depth)
    if c == 'adv': return d if p not in DEGREE else noun
    if c in ('noun', 'name', 'nadj', 'part') and p not in DEGREE:
        if raw == 'continue' and p2 not in ('de', 'd', 'en') or raw == 'présente' and c == 'name': return 'v'                    # la vie continue; de façon continue
        if raw == 'court' and (nx in PREPV or nx in ('très', 'souvent', 'tellement', 'toujours', 'sans', 'après', 'vite', 'partout', 'jusqu')): return 'v'
        if raw in ('dure', 'durent') and nx in ('minutes', 'heures', 'secondes', 'jours', 'tours', 'longtemps', 'leur', 'pour', 'jusqu', 'tant', 'toute', 'toujours', 'environ', 'plus', 'moins', 'depuis'): return 'v'
    if j < i - 1 and toks[j][1] in SUBJ: return 'v'
    einf = info(nx) if nx else None
    if c == 'verb':
        if d == 'v' and (nx in OBJD or einf and einf['W'] and not einf['n']): return 'v'
        return noun
    if c == 'part':
        j = i - 2; k = 0
        while j >= 0 and k < 3 and not mark[j + 1]:
            if toks[j][1] in AUX or toks[j][1] in ETRE: return noun
            j -= 1; k += 1
        return 'v' if not A or nx in OBJD else 'a'
    if c in ('adj', 'nadj') and c == 'adj' and p2 in DET | {'le', 'la', 'les', 'l'} and (fits(G, p2) or fits(A, p2)): return noun
    if c in ('adj', 'nadj', 'noun', 'name'):
        if nx in OBJD: return 'v' if verb_ok else noun
        if A: return 'v' if d == 'v' and nx else 'a'
        if s.isupper() and len(s) > 1 and d != 'v': return noun
        return 'v' if verb_ok else noun
    return d

_COMMA = re.compile(r',|[\-–—/]\s|\s[-–—]\s'); _STOP = re.compile(r'[.!?…:;„“”"»«()\[\]♪♥☆★~*•・|\n]|\s-\s|  '); _NUMBER = re.compile(r'\d[\d  .,]*(?:[eè]r?e?|e)?\s*$')
def marks(text, toks):
    """For each token what stands before it: 0 nothing, 1 a comma or dash, 2 the start of the line or the end of a sentence (also a colon, a
    bracket, a quotation mark), 3 a number (5 minutes)."""
    out, pos = [], 0
    for j, t in enumerate(toks):
        k = text.find(t[0], pos)
        if k < 0: out.append(2); continue
        g = text[pos:k]; pos = k + len(t[0])
        out.append(3 if j and _NUMBER.search(g) else 2 if not j or _STOP.search(g) else 1 if _COMMA.search(g) else 0)
    return out
_SV = _s('je j tu il on ils elle elles qui ne n me m te t se s y')
_NV = _s('faire fait fais faites donner donne prendre prends sent cherche cherches être')      # faire la plonge, donner le change
def rare(toks, i, mark=None):
    """A spelling whose second reading is rare in the games (frappes, bouche, plonge): that reading only where the word before leaves no doubt
    (tu frappes, qui bouche la vue; une accroche, faire la plonge). One that is nothing but the verb after such words (amènes, consulte) is the verb
    in every line that does not say otherwise. None: the dictionary form of its word form."""
    if not mark: mark = [2] + [0] * (len(toks) - 1)
    s, raw = toks[i][0], toks[i][1]; f = RARE.get(raw)
    p = prev(toks, mark, i); p2 = prev(toks, mark, i - 1) if p else ''; nx = toks[i + 1][1] if i + 1 < len(toks) and not mark[i + 1] else ''
    if not f or p and s[:1].isupper() and not s.isupper() and len(s) > 1: return None
    e = info(raw); usual = DFLT.get(raw)
    if p in ('le', 'la', 'les', 'l') and p2 in ('me', 'te', 'se', 'nous', 'vous') and f['v']: return f['v']            # tu me le présentes
    if p in _SV and not (p == 'te' and p2 == 'c'): return f['v'] if f['v'] and reading(raw, toks, i, mark) == 'v' else None
    if usual != 'v': return None                                      # secrète, moyenne: the noun or adjective, as its word form says
    if e['a'] and f['a'] and not e['k'] and (p in ETRE | DEGREE or p == 'et' and p2 in ('sain', 'saine', 'sains', 'saines')): return f['a']
    art = p in ('le', 'la', 'les', 'l') and (p2 in PREP or p2 in _NV or not p2 and nx not in ADV and nx not in OBJD)
    if (art or p in DET and not (p == 'un' and p2 == 'quelqu')) and fits(e['n'] or e['a'], p) or p in PREP and p != 'comme' and e['n']:
        return (f['n'] or f['a']) if reading(raw, toks, i, mark) != 'v' else None
    if SHARE.get(raw, 0) >= .9 and f['v'] and not f['a'] and mark[i] != 3 and p != 'en' and not before_noun(p, p2) and p not in ('tits', 'tites') and p not in DET and p not in CLIT and p not in PREP and p not in ETRE and p not in DEGREE: return f['v']
    return None
def decide(toks, i, mark=None):
    """the dictionary form of the spelling at i, or None (not one of the list, or nothing decides). toks: (surface, lower case, ...)"""
    f = FORMS.get(toks[i][1])
    if not f: return None
    if not mark: mark = [2] + [0] * (len(toks) - 1)
    raw = toks[i][1]
    if raw == 'seconde':                                              # une seconde fois; une seconde
        nx = toks[i + 1][1] if i + 1 < len(toks) and not mark[i + 1] else ''
        if mark[i] == 3 or not nx or prev(toks, mark, i) in ('par', 'chaque', 'demi'): return f['n']
        return f['a'] if info(nx)['n'] and nx not in PREP and nx not in ('plus', 'pas') else f['n']
    if raw == 'marine':                                               # la flore marine; la marine
        p = prev(toks, mark, i)
        return f['n'] if p in DET or p in CLIT or p in PREP else f['a']
    if raw == 'marie' and toks[i][0] == 'Marie' and (mark[i] or prev(toks, mark, i) not in SUBJ | CLIT): return f['n']      # Marie Curie; elle se marie
    r = reading(raw, toks, i, mark)
    return (f[r] or f['n'] or f['a']) if r in ('n', 'a') else f['v'] if r == 'v' else None
_load()
