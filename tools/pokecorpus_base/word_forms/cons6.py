"""English, French, German: one word, one dictionary form (12-27). Inflected forms of one word that stood under two words: bunte beside bunt,
spéciale beside spécial, shelves under shelve; and dictionary forms that are no words (lense, frechdach). Found by listing, for every stem,
the inflected forms that go to different dictionary forms, the dictionary forms that are themselves an inflected form of another one, and
the word forms that the word lists have as a dictionary form of their own; all read. Nouns and adjectives of one spelling stay as they were
(Tiefe and tief, partie and parti). Adds to inputs/word_forms_<lang>.tsv. Usage: cons6.py [-n] (after de5.py, on a built base)
WORDS: every form filed under the first word goes to the second; FORMS: single word forms."""
import csv, os, pickle, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
def _d(s): return dict(x.split('>') for x in s.split())
WORDS, FORMS = {}, {}
WORDS['en'] = _d("""lense>lens shelve>shelf thieve>thief mimick>mimic calve>calf wive>wife reprogramme>reprogram geminus>gemini wale>wales buss>bus hankie>hanky
 currie>curry overlie>overlay exemplifie>exemplify spacial>spatial localisation>localization disk>disc filet>fillet towards>toward backwards>backward
 forwards>forward afterwards>afterward outwards>outward onwards>onward upwards>upward skywards>skyward anyways>anyway amongst>among whilst>while
 unlinked>unlink unlinking>unlink unpaired>unpair unpairing>unpair uninstalled>uninstall moonbathing>moonbathe boppoyamas>boppoyama sootopolitans>sootopolitan
 bandwagoners>bandwagoner burnables>burnable castelias>castelia""")
FORMS["en"] = _d("""belay>belay ora>ora tamer>tamer judg>judge shelved>shelve shelve>shelve thieving>thieve thieve>thieve""")
WORDS['fr'] = _d("""spéciale>spécial certains>certain défensive>défensif offensive>offensif dorsale>dorsal caudale>caudal verticale>vertical horizontale>horizontal
 maximale>maximal initiale>initial interdimensionnelle>interdimensionnel joyeuse>joyeux explosive>explosif agressive>agressif patronne>patron partners>partner
 fertipousses>fertipousse fertihumides>fertihumide fertistables>fertistable fertiglus>fertiglu mystécristaux>mystécristal voltazélites>voltazélite
 ohmassacrites>ohmassacrite noigrumiers>noigrumier avant-gardistes>avant-gardiste chewing-gums>chewing-gum t-shirts>t-shirt trench-coats>trench-coat
 start-ups>start-up week-ends>week-end bolosses>bolosse compos>compo tutos>tuto punchlines>punchline currynaires>currynaire blagounettes>blagounette
 paléopotes>paléopote pommeraies>pommeraie microsommeils>microsommeil sympatoches>sympatoche hypés>hypé séparatrices>séparateur énergisées>énergisé
 criminelle>criminel impatiente>impatient serveuse>serveur constante>constant mutuelle>mutuel amicale>amical châtelaine>châtelain fiancée>fiancé
 exclusive>exclusif lente>lent nette>net débutante>débutant juteuse>juteux jardinière>jardinier étourdi>étourdir commerciale>commercial digitale>digital
 magistrale>magistral familiale>familial étroite>étroit douloureuse>douloureux minière>minier talentaffreuse>talentaffreux vibrante>vibrant
 glissante>glissant hivernale>hivernal collante>collant muette>muet pierreuse>pierreux errante>errant sourde>sourd demie>demi sainte>saint blonde>blond
 docteure>docteur travailleuse>travailleur chauffeuse>chauffeur irrationnelle>irrationnel bourgeoise>bourgeois désinscrite>désinscrire désinscrit>désinscrire
 navale>naval auteure>auteur latérale>latéral futée>futé prédéfinie>prédéfinir prédéfini>prédéfinir sataner>satané généré>générer régénéré>régénérer
 arrêté>arrêter pourri>pourrir tagué>taguer surlignées>surligner ébloui>éblouir dégueue>dégueu immortelle>immortel respectueuse>respectueux
 illumisienne>illumisien partielle>partiel romaine>romain mineure>mineur candidate>candidat exploratrice>explorateur visiteuse>visiteur topsurfeuse>topsurfeur
 skateuse>skateur sous-directrice>sous-directeur directrice>directeur porteuse>porteur cadette>cadet ouvrière>ouvrier meurtrière>meurtrier ingénieure>ingénieur
 mentore>mentor couturière>couturier chienne>chien extrasensorielles>extrasensoriel antérieurs>antérieur boguée>bogué roulante>roulant taillante>taillant
 rotative>rotatif courante>courant gé-niale>gé-nial bienvenue>bienvenu ados>ado labs>lab tags>tag tips>tip egos>ego noobs>noob blobs>blob pouets>pouet
 court-circuite>court-circuiter court-circuité>court-circuiter zolis>zoli zolie>zoli zolies>zoli chtite>chtit""")
FORMS['fr'] = _d("""tenus>tenir sacré>sacré sacrée>sacré sacrés>sacré sacrées>sacré sacree>sacré carrée>carré carrées>carré cliche>cliché cliches>cliché clichées>cliché
 affilée>affilée affilées>affilée affilee>affilée présentes>présent exposée>exposer exposées>exposer soupes>soupe terrasse>terrasse terrasses>terrasse terra>terra
 agonie>agonie assemblée>assemblée chaussée>chaussée piété>piété écosse>écosse vitres>vitre séquences>séquence stries>strie oeuvre>œuvre oeuvres>œuvre
 lite>lite basta>basta enclos>enclos vernis>vernis pavé>pavé pavés>pavé rosé>rosé reprise>reprise nécessité>nécessité matcha>matcha voila>voilà camera>caméra
 love>love bouboule>bouboule rosa>rosa mira>mira luis>luis gilles>gilles rosie>rosie chroma>chroma have>have gracias>gracias gracia>gracia data>data casa>casa
 rossa>rossa guivre>guivre boite>boîte boites>boîte ovide>ovide machina>machina matisse>matisse terri>terri violeta>violeta octavie>octavie carmina>carmina
 moussa>moussa ecume>écume dress>dress relaxante>relaxer relaxantes>relaxer relaxants>relaxer entraînante>entraîner tournoyante>tournoyer rougeoyante>rougeoyer
 rougeoyantes>rougeoyer rebondissante>rebondir rebondissants>rebondir flippante>flipper flippantes>flipper immobilisante>immobiliser immobilisantes>immobiliser
 galvanisante>galvaniser perturbantes>perturber renforçante>renforcer griffants>griffer griffantes>griffer repu>repu reclus>reclus croisées>croiser équipée>équiper
 équipées>équiper suspecte>suspect coquettes>coquet photographies>photographie adresses>adresse assemblées>assemblée triomphes>triomphe""")
WORDS['de'] = _d("""globale>global bunte>bunt unschlagbare>unschlagbar goldene>golden traumhafte>traumhaft pinke>pink verfügbare>verfügbar offene>offen saftige>saftig
 südliche>südlich schräge>schräg flache>flach bisherige>bisherig japanische>japanisch feierliche>feierlich innere>inner innerste>inner allgemeine>allgemein
 drahtlose>drahtlos ideale>ideal nördliche>nördlich internationale>international automatische>automatisch kosmische>kosmisch schlammige>schlammig coolste>cool
 schmale>schmal kaputte>kaputt lässige>lässig rissige>rissig hellblaue>hellblau mobile>mobil anwesende>anwesend ehrwürdige>ehrwürdig psychische>psychisch
 kuriose>kurios zwanglose>zwanglos horizontale>horizontal lokale>lokal rostige>rostig wesentliche>wesentlich rachsüchtige>rachsüchtig personalisierte>personalisiert
 dekorative>dekorativ maritime>maritim längliche>länglich rohe>roh vergilbte>vergilbt wissenswerte>wissenswert dezente>dezent violette>violett
 zutrauliche>zutraulich unachtsame>unachtsam tollste>toll herzhafte>herzhaft zeitliche>zeitlich niedrigste>niedrig unmögliche>unmöglich
 schweißtreibende>schweißtreibend frohe>froh rustikale>rustikal formidable>formidabel formidablen>formidabel trübe>trüb ungenutzte>ungenutzt
 unterlegene>unterlegen kürzliche>kürzlich ungewisse>ungewiss mehrfache>mehrfach seitliche>seitlich vierjährige>vierjährig fernöstliche>fernöstlich wirre>wirr
 hochkarätige>hochkarätig tiefgründige>tiefgründig durstige>durstig formelle>formell schuldige>schuldig amüsante>amüsant hyperkrasse>hyperkrass
 lebensgefährliche>lebensgefährlich ignorante>ignorant bekömmliche>bekömmlich ruppige>ruppig naturliebende>naturliebend närrische>närrisch
 futuristische>futuristisch langersehnten>langersehnt schartige>schartig tanzartige>tanzartig güldene>gülden unzureichende>unzureichend
 meistbietende>meistbietend asymmetrische>asymmetrisch burschikose>burschikos burschikosen>burschikos erdige>erdig zaghafte>zaghaft massige>massig
 superschnelle>superschnell supergeheime>supergeheim schweigsame>schweigsam furchtlose>furchtlos meistgewählte>meistgewählt langfristige>langfristig
 wählbare>wählbar unweigerliche>unweigerlich hehre>hehr tumbe>tumb unreine>unrein toughe>tough vehemente>vehement profundes>profund ödes>öde
 essentielles>essentiell statusverändernde>statusverändernd leistungsfördernde>leistungsfördernd leistungsfördernden>leistungsfördernd weiseste>weise
 einfachste>einfach vortrefflichste>vortrefflich natürlichste>natürlich letztere>letzterer quellende>quellend moosbedeckter>moosbedeckt
 moosbewachsene>moosbewachsen moosbewachsenen>moosbewachsen durchtriebene>durchtrieben durchtriebenes>durchtrieben nächstgelegene>nächstgelegen
 nächstgelegenen>nächstgelegen läuternde>läuternd läuternden>läuternd verschmitztes>verschmitzt uncooles>uncool supersten>super superst>super
 fitte>fit fitten>fit fittes>fit abstruse>abstrus abstruser>abstrus betretene>betreten befugte>befugt aktive>aktiv gerne>gern alleine>allein vorne>vorn
 nahe>nah drachen>drache beinah>beinahe solang>solange grade>gerade türe>tür zuhaus>zuhause unsre>unser unsrer>unser sämtlicher>sämtlich jeglicher>jeglich
 manch>mancher solch>solcher welch>welcher äußer>äußerer bereite>bereiten liebe>lieb liebste>lieb herzallerlieb>herzallerliebst
 waldesinneres>waldesinnere sechstes>sechst evolithen>evolith autschies>autschi bambushainen>bambushain flegmonruten>flegmonrute sturmböe>sturmbö
 wasserprojektile>wasserprojektil zigzachs-kiss>zigzachs-kissen pflanzen-kiss>pflanzen-kissen geckarbor-puppen>geckarbor-puppe registeel-puppen>registeel-puppe
 gufa-schleudern>gufa-schleuder metallstaube>metallstaub sternenstaube>sternenstaub pokémon-kokeshis>pokémon-kokeshi viso-casters>viso-caster c-gears>c-gear
 kampf-châtelaines>kampf-châtelaine aeos-juwelen-bonus-spezialmünzen>aeos-juwelen-bonus-spezialmünze doppelkampf-hallen>doppelkampf-halle
 unite-kampfbüros>unite-kampfbüro galar-masalas>galar-masala mele-meles>mele-mele ula-ulas>ula-ula pokémon-lagerungssystems>pokémon-lagerungssystem
 freundschaftshexagons>freundschaftshexagon pokémon-hauptlabors>pokémon-hauptlabor wela-vulkanparks>wela-vulkanpark holowear-effektsprays>holowear-effektspray
 kobalt-küstenlands>kobalt-küstenland dyna-riesennests>dyna-riesennest sturzbach-womans>sturzbach-woman trovato-tomatos>trovato-tomato lieblings-tms>lieblings-tm
 duellturm-siegen>duellturm-sieg bambussprosse>bambusspross ordenskontrolltoren>ordenskontrolltor ordenskontrolltore>ordenskontrolltor
 wachsmulche>wachsmulch wachsmulchen>wachsmulch feuchtmulche>feuchtmulch feuchtmulchen>feuchtmulch stabilmulche>stabilmulch stabilmulchen>stabilmulch
 neumulche>neumulch neumulchen>neumulch beerengurus>beerenguru kampfpass-spezialtickets>kampfpass-spezialticket ex-startdecks>ex-startdeck cpus>cpu
 coiffwaff-schnitte>coiffwaff-schnitt illumina-gigaletten>illumina-gigalette parallelfolienkart>parallelfolienkarte fluffmatt>fluffmatte rauchknoll>rauchknolle
 spassen>spaßen frechdach>frechdachs maskerad>maskerade hinabsteige>hinabsteigen babysitte>babysitten editier>editieren beimissen>beimessen
 runterfällen>runterfallen wimperntusch>wimperntusche großenteil>großenteils vorsichtshalb>vorsichtshalber hosenscheiß>hosenscheißer lorbeere>lorbeer
 krimskram>krimskrams prickel>prickeln volum>volume tasmanie>tasmanien malediv>malediven leggin>leggins dant>dante interagiere>interagieren
 initiiere>initiieren initialisiere>initialisieren zelebriere>zelebrieren errette>erretten platzier>platzieren bändig>bändigen erleuchte>erleuchten
 erstrahle>erstrahlen weiterentwickel>weiterentwickeln dabeihab>dabeihaben bezwing>bezwingen draufhab>draufhaben hochlad>hochladen steckenbleib>steckenbleiben
 zusammentu>zusammentun raushau>raushauen einmisch>einmischen andauer>andauern auto-koch>auto-kochen wegsperre>wegsperren innehatte>innehaben innehatten>innehaben
 maloch>malochen lechz>lechzen zermahl>zermahlen zerschnippel>zerschnippeln zugucke>zugucken lufthol>luftholen unterstutze>unterstützen unterstutzen>unterstützen
 spieldate>spieldaten bilddatum>bilddaten anmessen>angemessen tüt>tüte georgie>georgien bedienstete>bediensteter untergebene>untergebener
 forschungsreisende>forschungsreisender leidtragende>leidtragender bedürftige>bedürftiger springbrunn>springbrunnen medaill>medaille""")
FORMS['de'] = _d("""sicher>sicher dieser>dieser sollen>sollen danken>danken trotzen>trotzen schonen>schonen statten>statten mehren>mehren wilder>wild lieben>lieben
 raue>rau rauen>rau offenbaren>offenbaren versteckte>verstecken beliebte>beliebt beliebten>beliebt up-grade>up-grade
 erhalte>erhalten laufe>laufen baue>bauen empfange>empfangen weste>weste ältesten>alt allerstärkste>allerstark allergrößte>allergroß allerfeinstes>allerfein
 allercoolste>allercool interessanteste>interessant genialste>genial schlechteste>schlecht nötigste>nötig nötigst>nötig reichste>reich innigst>innig
 weltbester>weltbester schwerst>schwer sehnlichst>sehnlich ärgster>arg hinterst>hinterer allerliebste>allerliebst allerliebsten>allerliebst gewürzen>gewürz
 gewürzes>gewürz beeten>beet kristalline>kristallin kristallinen>kristallin spielinterne>spielintern spielinterner>spielintern modulinterne>modulintern
 modulinternen>modulintern leistungsbezogene>leistungsbezogen leistungsbezogenen>leistungsbezogen glaubhaften>glaubhaft bekloppten>bekloppt
 höchsteigene>höchsteigen höchsteigener>höchsteigen unwissenden>unwissend selbstgekochtes>selbstgekocht moosbewachsenes>moosbewachsen
 moosbewachsener>moosbewachsen grasbewachsener>grasbewachsen grasbewachsenen>grasbewachsen langgezogene>langgezogen langgezogenem>langgezogen
 unerhörte>unerhört unerlaubte>unerlaubt unruhestiftende>unruhestiftend kopfstehende>kopfstehend allwissender>allwissend bewusste>bewusst untoten>untot
 schwächelnde>schwächeln wackelnde>wackeln wackelndes>wackeln geschehene>geschehen playliste>playlist kartomaten>kartomat zehnte>zehnter zehntes>zehnter
 vierte>vierter vierten>vierter viertes>vierter jahrgangsbesten>jahrgangsbester marker>marker checker>checker campen>campen picknicker>picknicker
 picknickern>picknicker stopper>stopper anleitungssets>anleitungsset kompliziert>kompliziert komplizierte>kompliziert komplizierten>kompliziert
 vergangen>vergangen vergangenem>vergangen vergangenen>vergangen vergangenes>vergangen vergangene>vergangen vergangener>vergangen
 ausgewachsen>ausgewachsen ausgewachsene>ausgewachsen ausgewachsenen>ausgewachsen ausgewachsener>ausgewachsen ausgewachsenes>ausgewachsen
 raffinierte>raffiniert verspielte>verspielt verträumte>verträumt verträumten>verträumt erbitterte>erbittert begnadete>begnadet verlotterten>verlottert
 verlotterter>verlottert verlottertes>verlottert verblichenen>verblichen vereinzelte>vereinzelt vereinzelten>vereinzelt bewanderte>bewandert
 bewanderten>bewandert gepanzert>gepanzert gepanzerte>gepanzert personalisierter>personalisiert personalisiertes>personalisiert ernstzunehmende>ernstzunehmend""")
# German participles: a participle and its inflected forms go to one word, the verb (verputzt, verputzte: verputzen; gesehene: sehen), unless
# FORMS above has them. Left out: adjectives and nouns that only look like the participle of the verb of the same spelling.
NOPART = set("""vertraut angestellt auserwählt erwachsen verbündet vorgesetzt gelehrt gesandt außenstehend sicherheitsbeauftragt büroangestellt bereit bericht bestand verstand
 gebot gehalt gebet gefährt verdienst begleit betracht behält verrät verbot unterricht verzicht gestalt geschicht verbund geleit erspart geliebt gebiet verkauf verlust
 angebot unterlegen verblieben gewonn gefund vermiet bewohn erfind entfern vertret verein verwalt verlern ergeben bescheiden verlegen verschieden""".split())
PART = re.compile(r'(?:\w*?ge\w+(?:t|en)|\w+iert|(?:\w*?)(?:ver|be|er|ent|zer|über|unter|miss|voll|wieder|um|hinter)\w+(?:t|en)|\w+end)$')
def run(L, write):
    P = os.path.join(C.HERE, 'inputs', f'word_forms_{L}.tsv')
    MAP = pickle.load(open(C.p('forms', L, '_map.pkl'), 'rb')); inv = collections.defaultdict(list)
    for k, v in MAP.items(): inv[v].append(k)
    T = {}; gone = []
    for v, u in WORDS[L].items():
        ks = [k for k in inv.get(v, []) if k not in FORMS[L]]
        if not ks: gone.append(v)
        for k in ks: T[k] = u
    for k, u in FORMS[L].items():
        if k in MAP: T[k] = u
        elif k == 'anleitungssets': T[k] = u              # only as the last part of a compound
        else: gone.append(k)
    if L == 'de':
        for b, v in MAP.items():
            if b in NOPART or b in T or '-' in b or len(b) < 5 or not PART.match(b): continue
            G = [b + x for x in ('e', 'en', 'er', 'es', 'em') if b + x in MAP and b + x not in T]
            lab = {MAP[f] for f in G if MAP[f] != v}
            if not lab or not v.endswith('n') and v != b: continue
            if v == b:                                # the bare form stands for itself: is there a verb the others go to?
                vs = [x for x in lab if x.endswith('n') and x not in G]
                if len(vs) != 1: continue
                v = vs[0]; T[b] = v
            for f in G:
                if MAP[f] == b or MAP[f] in G: T[f] = v
    odd = sorted({u for u in T.values() if u not in inv and u not in MAP})
    rows = {r['form']: r for r in csv.DictReader(open(P, encoding='utf-8'), delimiter='\t')}; n = 0
    if L == 'de' and '-n' in sys.argv: print('participles:', ' '.join(f'{k}>{u}' for k, u in T.items() if k not in FORMS[L] and k not in WORDS[L] and PART.match(re.sub('(e|en|er|es|em)$', '', k)) and MAP[k] != u))
    for w, l in T.items():
        if MAP.get(w) == l and (w not in rows or rows[w]['counts_as'] == l): continue
        old = rows.get(w); n += 1
        rows[w] = {'form': w, 'counts_as': l, 'forms_py': old['forms_py'] if old else MAP.get(w, w), 'reason': 'by hand, one word one form', 'uses': old['uses'] if old else ''}
    print(L, 'word forms changed', n, '| nothing to change:', ' '.join(gone), '| new dictionary forms:', ' '.join(odd))
    if write:
        with open(P, 'w', encoding='utf-8', newline='') as fh:
            wr = csv.DictWriter(fh, ['form', 'counts_as', 'forms_py', 'reason', 'uses'], delimiter='\t', lineterminator='\n'); wr.writeheader()
            for r in rows.values(): wr.writerow(r)
for L in ('en', 'fr', 'de'): run(L, '-n' not in sys.argv)
