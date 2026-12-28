"""English, French, German: one word, one dictionary form (12-27). Inflected forms of one word that stood under two words: bunte beside bunt,
spéciale beside spécial, shelves under shelve; and dictionary forms that are no words (lense, frechdach). Found by listing, for every stem,
the inflected forms that go to different dictionary forms, the dictionary forms that are themselves an inflected form of another one, and
the word forms that the word lists have as a dictionary form of their own; all read. Nouns and adjectives of one spelling stay as they were
(Tiefe and tief, partie and parti). Adds to inputs/word_forms_<lang>.tsv. Usage: cons6.py [-n] (after de5.py, on a built base)
WORDS: every form filed under the first word goes to the second; FORMS: single word forms. The last ones were found by comparing how each form
of a word is translated with how its other forms are (fällt, falls, had stood under fällen, to fell; Kalos under a word kalo), and by
listing the dictionary forms that the texts themselves never have."""
import csv, os, pickle, re, sys, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
def _d(s): return dict(x.split('>') for x in s.split())
WORDS, FORMS = {}, {}
WORDS['en'] = _d("""lense>lens shelve>shelf thieve>thief mimick>mimic calve>calf wive>wife reprogramme>reprogram geminus>gemini wale>wales buss>bus hankie>hanky
 currie>curry overlie>overlay exemplifie>exemplify spacial>spatial localisation>localization disk>disc filet>fillet towards>toward backwards>backward
 forwards>forward afterwards>afterward outwards>outward onwards>onward upwards>upward skywards>skyward anyways>anyway amongst>among whilst>while
 unlinked>unlink unlinking>unlink unpaired>unpair unpairing>unpair uninstalled>uninstall moonbathing>moonbathe boppoyamas>boppoyama sootopolitans>sootopolitan
 bandwagoners>bandwagoner burnables>burnable castelias>castelia okay>ok doughnut>donut speciality>specialty ambience>ambiance sizeable>sizable
 hurray>hooray hurrah>hooray hullo>hello hallo>hello deja>déjà
 clubmates>clubmate showoffs>showoff ghosties>ghostie hotelmates>hotelmate kneepads>kneepad eyestalks>eyestalk moondials>moondial lunks>lunk phytoncides>phytoncide
 noncelebrities>noncelebrity brainspaces>brainspace pickax>pickaxe darndest>darn darest>dare interfererererererere>interfere""")
FORMS["en"] = _d("""duking>duking somek>somek jes>jes media>media specie>species lay>lay psyched>psych outskirt>outskirts shears>shear justys>justy prologues>prologue condominums>condominium belay>belay ora>ora tamer>tamer judg>judge shelved>shelve shelve>shelve thieving>thieve thieve>thieve""")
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
FORMS['fr'] = _d("""sucrée>sucré sucrés>sucré sucree>sucré sucrées>sucré sucré>sucré rusés>rusé rusée>rusé rusées>rusé rusé>rusé argenta>argenta amarree>amarrée maria>maria melo>melo angeline>angeline trov>trov ondes-sur-mer>ondes-sur-mer auffrac-les-congères>auffrac-les-congères leo>léo memoria>mémoria alizee>alizée alizée>alizée
 levy>lévy serena>séréna jerome>jérôme irene>irène kevin>kévin cuiller>cuillère cuillers>cuillère baille>bâiller ailes-royales>aile-royale fesait>faire
 avant-première>avant-première avant-premières>avant-première balai-brosse>balai-brosse bien-fondé>bien-fondé caresse-joue>caresse-joue chassé-croisé>chassé-croisé
 chassés-croisés>chassé-croisé ci-jointes>ci-joint ci-joint>ci-joint code-barres>code-barres compte-rendu>compte-rendu comptes-rendus>compte-rendu contre-la-montre>contre-la-montre coordon-né>coordonné
 croque-croque>croque-croque cueilleur-né>cueilleur-né nageur-né>nageur-né douce-amère>doux-amer as-tu-vu>as-tu-vu de-la-mort-qui-tue>de-la-mort-qui-tue république-unie>république-unie
 sauf-conduit>sauf-conduit saltimbanque-né>saltimbanque-né saltimbanques-nés>saltimbanque-né sous-entendus>sous-entendu sous-entendu>sous-entendu pièce-jointe>pièce-jointe pièces-jointes>pièce-jointe pêle-mêle>pêle-mêle
 quatre-heures>quatre-heures qui-vous-savez>qui-vous-savez prêchi-prêcha>prêchi-prêcha sucrées-salées>sucré-salé sucrée-salée>sucré-salé tout-venant>tout-venant presse-papiers>presse-papiers
 remue-nageoires>remue-nageoires souffle-spores>souffle-spores guets-apens>guet-apens guet-apens>guet-apens pique-niqueurs>pique-niqueur starting-blocks>starting-block espace-brisé>espace-brisé
 r'pêcherai>repêcher scriptes>scripter scripter>scripter granités>granité foret>forêt forets>forêt episode>épisode episodes>épisode assène>asséner assènent>asséner cafét>cafèt ecorcia>écorcia ebènelle>ébènelle pokemon>pokémon
 magnétoscope>magnétoscope magnetoscope>magnétoscope triathlète>triathlète triathlètes>triathlète triathletes>triathlète gigote-ment>gigotement time-rate>time-rate
 tenus>tenir sacré>sacré sacrée>sacré sacrés>sacré sacrées>sacré sacree>sacré carrée>carré carrées>carré cliche>cliché cliches>cliché clichées>cliché
 affilée>affilée affilées>affilée affilee>affilée présentes>présent exposée>exposer exposées>exposer soupes>soupe terrasse>terrasse terrasses>terrasse terra>terra
 agonie>agonie assemblée>assemblée chaussée>chaussée piété>piété écosse>écosse vitres>vitre séquences>séquence stries>strie oeuvre>œuvre oeuvres>œuvre
 lite>lite basta>basta enclos>enclos vernis>vernis pavé>pavé pavés>pavé rosé>rosé reprise>reprise nécessité>nécessité matcha>matcha voila>voilà camera>caméra
 love>love bouboule>bouboule rosa>rosa mira>mira luis>luis gilles>gilles rosie>rosie chroma>chroma have>have gracias>gracias gracia>gracia data>data casa>casa
 rossa>rossa guivre>guivre boite>boîte boites>boîte ovide>ovide machina>machina matisse>matisse terri>terri violeta>violeta octavie>octavie carmina>carmina
 moussa>moussa ecume>écume dress>dress relaxante>relaxer relaxantes>relaxer relaxants>relaxer entraînante>entraîner tournoyante>tournoyer rougeoyante>rougeoyer
 rougeoyantes>rougeoyer rebondissante>rebondir rebondissants>rebondir flippante>flipper flippantes>flipper immobilisante>immobiliser immobilisantes>immobiliser
 galvanisante>galvaniser perturbantes>perturber renforçante>renforcer griffants>griffer griffantes>griffer repu>repu reclus>reclus croisées>croiser équipée>équiper
 équipées>équiper suspecte>suspect coquettes>coquet photographies>photographie adresses>adresse assemblées>assemblée triomphes>triomphe
 mele-mele>mele-mele offri-aura>offri-aura offri-auras>offri-aura o-aura>o-aura o-auras>o-aura elsa-mina>elsa-mina marie-lise>marie-lise nord-est>nord-est sud-est>sud-est
 vice-versa>vice-versa cache-cache>cache-cache soi-disant>soi-disant états-unis>états-unis etats-unis>états-unis royaume-uni>royaume-uni qui-vive>qui-vive
 ci-joint>ci-joint ci-jointe>ci-joint ci-joints>ci-joint vis-à-vis>vis-à-vis passe-passe>passe-passe déjà-vu>déjà-vu cogne-cogne>cogne-cogne
 va-et-vient>va-et-vient outre-tombe>outre-tombe aigue-marine>aigue-marine main-forte>main-forte danse-folle>danse-folle vise-et-tire>vise-et-tire
 sans-gêne>sans-gêne eau-hisse>eau-hisse tout-va>tout-va ya-ta>ya-ta sanda-su>sanda-su sucré-salé>sucré-salé quelques-uns>quelques-uns quelques-unes>quelques-uns
 moti-soutiens>moti-soutien nouveau-né>nouveau-né nouveau-nés>nouveau-né nouveau-née>nouveau-né dernier-né>dernier-né dresseur-né>dresseur-né dresseurs-nés>dresseur-né
 dresseuse-née>dresseur-né nageur-né>nageur-né saltimbanques-nés>saltimbanque-né bien-aimé>bien-aimé bien-aimée>bien-aimé bien-aimés>bien-aimé bien-aimées>bien-aimé
 impo-psy-ble>impo-psy-ble nord-pas-de-calais>nord-pas-de-calais virginie-occidentale>virginie-occidentale mongolie-intérieure>mongolie-intérieure
 australie-occidentale>australie-occidentale australie-méridionale>australie-méridionale terre-neuve>terre-neuve jean-charge>jean-charge
 poussinets>poussinet abajoues>abajoue ultraperformante>ultraperformant volcanophiles>volcanophile abracadabrantesques>abracadabrantesque dravites>dravite snowboarders>snowboarder
 cronuts>cronut cocotterais>cocotteraie photosynthétise>photosynthétiser roxxes>roxxer téléverse>téléverser téléversé>téléverser smurfe>smurfer envéré>enverrer brutasses>brutasse
 cheaté>cheater classieuses>classieux compactées>compacter dézingué>dézinguer pluricentenaires>pluricentenaire pugilistiques>pugilistique virelangues>virelangue topissimes>topissime
 ferrovipathes>ferrovipathe ferroviphiles>ferroviphile ferromodélistes>ferromodéliste incognoscibles>incognoscible extraprofessionnelles>extraprofessionnel extracurriculaires>extracurriculaire
 extrasensationnels>extrasensationnel ajoutables>ajoutable recapte>recapter remélange>remélanger repapillonne>repapillonner retonifie>retonifier réutilisera>réutiliser splitte>splitter
 surkiffe>surkiffer surmotivés>surmotivé cornaque>cornaquer enjaille>enjailler purpurine>purpurin streame>streamer drupéoles>drupéole phytoncides>phytoncide nigiris>nigiri maturés>maturé
 fusionnels>fusionnel émédaillé>médailler embenés>embêter
 abîme>abîme abime>abîme eleve>élève pêcha>pêcha pecha>pêcha épice>épice epice>épice""")
WORDS['de'] = _d("""multiplen>multipel multiple>multipel kamerakäuze>kamerakauz rankenhieben>rankenhieb herbstfarben>herbstfarbe pastellhaarfarben>pastellhaarfarbe illumina-megaletten>illumina-megalette illumina-ultragigaletten>illumina-ultragigalette intergalaktische>intergalaktisch
 mitgliedschaftsspezifische>mitgliedschaftsspezifisch hightech-monitoren>hightech-monitor effektmimen>effektmime drachenklauen>drachenklaue giftklauen>giftklaue stahlklauen>stahlklaue attacken-type>attacken-typ megakrasse>megakrass
 holowear-sammelboni>holowear-sammelbonus ba-sisordens>basisorden pokémon-schutzaktionen>pokémon-schutzaktion pokémon-schutzprojekts>pokémon-schutzprojekt pokémon-schutzverbände>pokémon-schutzverband
 sinnoh-tanzwettbewerbs>sinnoh-tanzwettbewerb spitzenmäßige>spitzenmäßig stadtbauskills>stadtbauskill superwasserdüsenfälle>superwasserdüsenfall team-star-absatzschuhe>team-star-absatzschuh
 kühlend>kühlen vibrierend>vibrieren wehklagend>wehklagen joggend>joggen skatend>skaten gierend>gieren gellend>gellen herannahend>herannahen lohend>lohen läuternd>läutern leerend>leeren verwesend>verwesen schwindelnd>schwindeln
 schneidend>schneiden knospend>knospen kündend>künden dreinblickend>dreinblicken einend>einen ermattend>ermatten fiepend>fiepen gleichend>gleichen grenzend>grenzen herumlungernd>herumlungern herumtollend>herumtollen piksend>piksen rockend>rocken
 rivalisierend>rivalisieren wetteifernd>wetteifern revitalisierend>revitalisieren terakristallisierend>terakristallisieren kaspernd>kaspern aufheiternd>aufheitern globale>global bunte>bunt unschlagbare>unschlagbar goldene>golden traumhafte>traumhaft pinke>pink verfügbare>verfügbar offene>offen saftige>saftig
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
FORMS['de'] = _d("""verdächtigen>verdächtig fällt>fallen fällst>fallen hinunterfällst>hinunterfallen gelangen>gelangen gelangst>gelangen angelangst>angelangen bereiten>bereiten daten>daten sprachdaten>sprachdaten videodaten>videodaten selben>selbe herzens>herz
 etikette>etikette nischt>nichts würdige>würdig behände>behände käpten>kapitän käpt>kapitän zurate>zurate tip>tipp fotto>foto kabus>kabu
 kalos>kalos erzelingen>erzelingen emeritae>emeritae laven>laven dome>dome salvatore>salvatore norme>norme
 aufleveln>aufleveln aufzumischen>aufmischen dazwischenzufunken>dazwischenfunken dorthingelangen>dorthingelangen draufloszumalen>drauflosmalen einflauschen>einflauschen
 hinunterzuzischen>hinunterzischen hierherzugelangen>hierhergelangen neuzuknüpfen>neuknüpfen einmuscheln>einmuscheln großgewachsene>großgewachsen dazuzählen>dazuzählen rausstarren>rausstarren
 steig>steigen überreife>überreif überreifen>überreif zwirbel>zwirbel gefallen>gefallen fur>für zuruck>zurück uber>über heruberwandern>herüberwandern spure>spüren rollläden>rollladen debut>debüt parfum>parfüm pokemon>pokémon crypto-pokemon>crypto-pokémon city-cafe>city-café
 bekannterweise>bekannterweise leichtfällt>leichtfallen drauffällt>drauffallen kühlgehalten>kühlhalten näherstanden>näherstehen näherzuziehen>näherziehen kampunfähigen>kampfunfähig umflechten>umflechten
 sicher>sicher dieser>dieser sollen>sollen danken>danken trotzen>trotzen schonen>schonen statten>statten mehren>mehren wilder>wild lieben>lieben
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
 pokécoupons>pokécoupon elysien-tempelruinen>elysien-tempelruine theia-himmelsruinen>theia-himmelsruine pokédex-forschungsvereins>pokédex-forschungsverein hypertranks>hypertrank
 hypertränke>hypertrank supertränke>supertrank supertranks>supertrank pokémon-zweierkombos>pokémon-zweierkombo miltank-käseschnitten>miltank-käseschnitte z-kraftrings>z-kraftring
 blumenfarben>blumenfarbe dachfarben>dachfarbe fensterfarben>fensterfarbe dornendinger>dornending trainergespanne>trainergespann donutläden>donutladen dyna-riesennester>dyna-riesennest
 rattfratzmägen>rattfratzmagen bingo-einsatzpunkte>bingo-einsatzpunkt attacken-effekteinstellungen>attacken-effekteinstellung beruehrt>berühren einzel-wechselkampfs>einzel-wechselkampf
 multikampf-räumen>multikampfraum doppelkampf-räumen>doppelkampfraum einzelkampf-räumen>einzelkampfraum
 nicer>nice nices>nice nicen>nice meganices>meganice giga-nicer>giga-nice giga-nices>giga-nice super-nices>super-nice ultrastellares>ultrastellar bezirzte>bezirzen
 giftgetränkten>giftgetränkt sickernde>sickern springfideles>springfidel zwiegespaltene>zwiegespalten freshere>fresh freshe>fresh großblättrige>großblättrig haarfeine>haarfein
 halbstarke>halbstark hippeste>hipp sauerstofffreier>sauerstofffrei schmerzverzerrte>schmerzverzerrt schnippse>schnipsen selbstgefangenes>selbstgefangen sublimes>sublim
 ultramoderne>ultramodern zerborstene>zerbersten abendfinstres>abendfinster altersgemäße>altersgemäß ausgeblichen>ausbleichen baubegabten>baubegabt beklufteten>bekluftet
 bezopftes>bezopft blattgoldener>blattgolden blumenübersäte>blumenübersät bretterte>brettern bretterst>brettern dahergesurften>dahersurfen ergatternde>ergattern
 frischverliebten>frischverliebt halbgares>halbgar hellpinke>hellpink hinfortspülten>hinfortspülen hochexquisite>hochexquisit megakrasse>megakrass meerumspülte>meerumspült
 neunmalkluge>neunmalklug neunmalklugen>neunmalklug ortsweiten>ortsweit plüschene>plüschen shoppe>shoppen sicherererere>sicher stachelbewehrten>stachelbewehrt
 steingewordene>steingeworden superdicke>superdick superkrasse>superkrass superlauten>superlaut supermegaseltenes>supermegaselten topfitten>topfit träller>trällern
 ultrafetten>ultrafett unsensible>unsensibel unsensibler>unsensibel vergorene>vergären verknäulten>verknäult krauser>kraus verrohteste>verroht verklicker>verklickern
 geflunkert>flunkern gefrizzelt>frizzeln brizzelt>brizzeln gebrizzelt>brizzeln gebritzelt>britzeln britzelst>britzeln rummst>rummsen stubbst>stupsen angeteast>anteasen
 aufgelevelt>aufleveln abkupfert>abkupfern gehyped>hypen hypt>hypen vorbeigedüst>vorbeidüsen hergedüst>herdüsen herbeigedüst>herbeidüsen davongedüst>davondüsen endkrassen>endkrass
 rankenumschlungenen>rankenumschlungen dichtbewachsenen>dichtbewachsen megaheißen>megaheiß büroeigenen>büroeigen arkanen>arkan geskatet>skaten getoastet>toasten
 heruntergespult>herunterspulen hinuntergesogen>hinuntersaugen hochgeheimen>hochgeheim kampfbesessenen>kampfbesessen krassestens>krass massivst>massiv
 nebelverhangenen>nebelverhangen rosaweißen>rosaweiß rotgesehen>rotsehen rumposaunt>rumposaunen herumposaunt>herumposaunen soulfullen>soulful stählst>stählen
 starrköpfigst>starrköpfig spazierengeschwommen>spazierenschwimmen wegputzel>wegputzeln wegbrutzel>wegbrutzeln weggepilzt>wegpilzen weggeslasht>wegslashen weiterziehn>weiterziehen
 zuckel>zuckeln zusammenfriemelst>zusammenfriemeln zusammengeklöppelt>zusammenklöppeln zartbitteren>zartbitter locker-flockiges>locker-flockig hinzugelangen>hingelangen
 rauszuwinden>rauswinden rumzuschrauben>rumschrauben rumzublödeln>rumblödeln rumzunerven>rumnerven wegzunicken>wegnicken herumzuposaunen>herumposaunen herumzuzwirbeln>herumzwirbeln
 herunterzuspulen>herunterspulen hinunterzurutschen>hinunterrutschen herzurutschen>herrutschen loszurollen>losrollen mitzuwippen>mitwippen nachzuspionieren>nachspionieren
 hochzugondeln>hochgondeln reinzupflanzen>reinpflanzen umherzuschwingen>umherschwingen davonzublasen>davonblasen wiederzubeschaffen>wiederbeschaffen
 wiederzuverwerten>wiederverwerten wiederzutreffen>wiedertreffen anzugelangen>angelangen herauszuächzen>herausächzen
 z-wechseldich>z-wechseldich z-bunker>z-bunker giga-schlacke>giga-schlacke tohaido-düse>tohaido-düse mimikry-zirkel>mimikry-zirkel piff-paff>piff-paff
 knack-knack>knack-knack schwarz-weiß>schwarz-weiß rupps-klink>rupps-klink pokémon-bändiger>pokémon-bändiger auto-koch>auto-koch zisch-spritz>zisch-spritz
 klapp-klapp-klapp>klapp-klapp-klapp angr-wert>angriffs-wert vert-wert>verteidigungs-wert init-wert>initiative-wert spez-wert>spezial-wert spez-werte>spezial-wert
 vert-werte>verteidigungs-wert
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
# (new, 12-27) the first parts of separable verbs, longest first; words that look like one and are none
SEP = sorted('''ab an auf aus bei durch ein fort her hin los mit nach um vor weg zu zurück zusammen weiter wieder nieder empor vorbei raus rein rum rüber runter rauf
 ran hoch heraus herein herum herüber herunter heran hinaus hinein hinüber hinunter hinauf hinab hinweg hinfort hierher hierhin hier dorthin dahin daher dahinter da dabei
 daneben danieder darnieder darüber darunter dar davon davor daran darauf dazu dazwischen dagegen drauf drauflos drüber drunter drein drin durcheinander entzwei beiseite
 beisammen gegeneinander nebeneinander ineinander übereinander untereinander voneinander zueinander auseinander aufeinander aneinander heim hinterher hervor herbei herab
 herauf hinzu voran voraus vorüber zurecht zuteil zunichte fest frei bereit bloß klar kennen kaputt fertig statt teil übrig überein umher aufrecht entgegen entlang gleich
 gut gern wohl irre krank lahm leicht leise nahe offen preis schief schlapp schwarz sauber still tot wahr weh weich weis warm wach wett wichtig klein lang leer lieb satt
 stand voll allein gerade groß'''.split(), key=len, reverse=True)
SELF = set('umzäunen hierhergelangen dazuschreiben hinzubauen wohlvertraut hochinteressiert altbewährt hinzugeben hinzukommen hinzunehmen hinzufügen hinzuziehen hinzugewinnen hinzutun'.split())
INF = re.compile('(?:en|ern|eln|tun|sein)$')
# (new, 12-27) forms that the chat which builds the general corpus filed differently (general_corpus/forms_differing_from_games.tsv, 213 forms), read in
# the lines of the games. Taken over from there but for: hms, sales, massé, magne, tapie, lamine, adams, sick (the games mean something else),
# mme and mlle (abbreviations stay as written, rulebook 5.9a), and some 50 German spellings that are two words (word_forms/two_forms.py).
# The French pronouns and possessives stand under their own word now (je apart from moi, votre apart from son), as there. l', d', n' are handled in
# apostrophes.py; a letter that stands alone is a letter (N, the character; C).
FORMS['en'].update(_d("""utilise>utilize protege>protégé sans>sans mars>mars armored>armor goodies>goody ca>ca gamer>gamer pied>pied premises>premises bois>bois sears>sears analyse>analyze brooks>brooks dolores>dolores organise>organize saute>sauté
 symbolise>symbolize opera>opera sanders>sanders andreas>andreas nils>nils licence>license inning>inning spade>spade galen>galen redd>redd utilisation>utilization maladies>malady lun>lun ment>ment pura>pura rhodes>rhodes fleming>fleming hicks>hicks
 morales>morales cancellations>cancellation greaves>greaves thoughts>thought mixing>mix mixes>mix mixin>mix
 lv>level lvl>level rt>route pwr>power wha>what"""))        # last line: abbreviations of game terms, and Wha—?
FORMS['fr'].update(_d("""qu-qu>que beaux-arts>beaux-arts casse-pieds>casse-pieds je>je des>des tu>tu l>l d>d c>c j>j m>m n>n s>s t>t me>me te>te mon>mon votre>votre ils>il mes>mon ma>mon leur>leur tes>ton vos>votre notre>notre nos>notre leurs>leur elles>elle eux>eux moi>moi toi>toi lui>lui
 usa>usa pa>pa rené>rené philippines>philippines casas>casas rama>rama fût>être mina>mina lorraine>lorraine vine>vine skies>skies galles>galles toscane>toscane wells>wells hughes>hughes laos>laos presqu>presque salarié>salarié lima>lima nes>nes
 campos>campos paris>paris roberts>roberts toma>toma indienne>indien indiennes>indien state>state states>states modéré>modéré modérée>modéré fia>fia tomas>tomas pisa>pisa press>press santos>santos conjointe>conjoint conjoints>conjoint pana>pana tale>tale
 poussa>pousser
 déso>désolé att>attaque pui>puissance chang>changement acc>accord ascens>ascenseur myst>mystère pouv>pouvoir lvl>level"""))
FORMS['de'].update(_d("""einig>einig gefallt>gefallen gehorcht>gehorchen wohle>wohl näschte>nächster dice>dice tips>tipp gräbern>grab lost>lost personalisierten>personalisieren personalisierte>personalisieren personalisierter>personalisieren met>met pick>pick nick>nick aires>aires swing>swing damien>damien milk>milk turtle>turtle sehn>sehen
 port>port arte>arte manier>manier ordre>ordre vorhergehende>vorhergehen vorhergehenden>vorhergehen gare>gare konnt>können funden>fund durchfahrt>durchfahrt mala>mala states>states letzteren>letzterer letztere>letzterer letzteres>letzterer
 letzterem>letzterer walker>walker mutmaßliche>mutmaßlich planer>planer peters>peters bit>bit werdenden>werden vormals>vormals rogers>rogers hughes>hughes demütig>demütig reichert>reichert tucker>tucker durchblicken>durchblicken
 niederschlagen>niederschlagen bewuchs>bewuchs frühstücken>frühstücken well>well sick>sich
 init>initiative lv>level lvl>level att>attacke vors>vorsitzender zwo>zwei sonn>sonn"""))
def refs(L):
    """uses per word form in the general corpus and in the base"""
    import gzip
    ref, uses, low = {}, collections.Counter(), collections.Counter()      # low: written without a capital
    with gzip.open(os.path.join(C.GC, f'word_forms_{L}.tsv.gz'), 'rt', encoding='utf-8') as f:
        next(f)
        for x in f: w, n, _ = x.rstrip('\n').split('\t'); ref[w] = int(n)
    for g in C.ORDER:
        if os.path.exists(C.p('tok', f'{g}.pkl.gz')):
            for rec in pickle.load(gzip.open(C.p('tok', f'{g}.pkl.gz'))).values():
                for t in rec.get(L, ()):
                    if not t[2]: uses[t[1]] += 1; low[t[1]] += t[0][:1].islower()
    return ref, uses, low
def run(L, write):
    REF, USES, LOW = refs(L)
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
    if L == 'de':                       # separable verbs whose infinitive the texts do not have: hierhergezogen, dabeihat, rumzuhocken
        for w in MAP:
            if MAP[w] != w or w in T or '-' in w or REF.get(w, 0) > 20 or LOW.get(w, 0) < USES.get(w, 0) / 2 or w in SELF: continue
            for p in SEP:
                f = w[len(p):]
                if not w.startswith(p) or len(f) < 3: continue
                z = f[2:]
                if f.startswith('zu') and MAP.get(z) == z and INF.search(z): T[w] = p + z; break
                if MAP.get(f, f) != f and INF.search(MAP[f]) and not f.endswith('end'): T[w] = p + MAP[f]; break
    if L == 'fr':                       # names in capitals without accents: CELADOPOLE beside Céladopole
        flat = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x) if not unicodedata.combining(c)).replace('œ', 'oe')
        acc = collections.defaultdict(list)
        for w in MAP:
            if flat(w) != w: acc[flat(w)].append(w)
        for w in MAP:
            if w in T or w not in acc or len(w) < 4 or REF.get(w, 0) >= 40 or flat(MAP[w]) != w or w in ('regi', 'hola', 'thais'): continue
            a = max(acc[w], key=lambda x: USES.get(x, 0))
            if a[-1] == 'é' and w[-1] == 'e' and REF.get(w, 0): continue      # mite is a moth, mité moth-eaten
            if USES.get(a, 0) >= 2 and MAP[w] != MAP[a] and REF.get(w, 0) <= 5 * REF.get(a, 0) + 5: T[w] = T.get(a, MAP[a])
        if '-n' in sys.argv: print('accents:', ' '.join(f'{k}>{u}:{USES.get(k, 0)}' for k, u in T.items() if k in acc and k not in FORMS[L] and MAP[k] != u))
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
