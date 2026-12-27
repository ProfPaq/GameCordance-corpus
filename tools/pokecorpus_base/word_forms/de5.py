"""German: a last reading of the compounds (12-26). A noun compound goes by its last part as a noun (Pokémon-Kämpfen, dative plural, under
Pokémon-Kampf, not kämpfen; Joggingrunde under -runde, not rund); plurals the word lists do not have (Warpfelder, Kampfmodi); adjectives
left with an ending (telekinetischer); ss for ß from capitals (REISSZAHN) and ß in the old spelling (Galarnuß). Found by comparing every
compound with the dictionary form of its last part, all read. Adds to inputs/word_forms_de.tsv. Usage: de5.py (after assemble2.py)"""
import csv, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config as C
P = os.path.join(C.HERE, 'inputs', 'word_forms_de.tsv')
MAP = pickle.load(open(C.p('forms', 'de', '_map.pkl'), 'rb'))
def _d(s): return dict(x.split('>') for x in s.split())
NOUN = {}                                      # last part of a hyphenated or joined compound -> its noun
LAST = _d("""kämpfen>kampf rufe>ruf rufen>ruf tausche>tausch tauschen>tausch spielen>spiel pack>pack stand>stand laden>laden stellen>stelle geschossen>geschoss wünsche>wunsch
 zentrale>zentrale liebe>liebe gewinne>gewinn waren>ware sitze>sitz sitzen>sitz verband>verband würde>würde warte>warte macht>macht fliege>fliege fresser>fresser dichte>dichte festen>fest
 besuchen>besuch fallen>falle zahlen>zahl weisen>weise ködern>köder schmelze>schmelze ramme>ramme schlappe>schlappe junges>junges schau>schau vierer>vierer checker>checker verlängerer>verlängerer biss>biss""")
HYPH = """pokémon-kämpfen link-kämpfen unite-kämpfen trainer-kämpfen colosseum-kämpfen cpu-kämpfen wi-fi-kämpfen pokétopia-kämpfen konnex-kämpfen event-kämpfen weltmeisterschafts-kämpfen online-kämpfen liga-kämpfen karacho-kämpfen
 kampfzonen-kämpfen feld-kämpfen doppel-kämpfen auto-kämpfen pokémon-rufe pokémon-rufen pikachu-rufe zugabe-rufe ultraschall-rufe pokémon-tausche link-tausche gts-tausche konnex-tausche spielzeug-tausche safari-tauschen kleinstein-tauschen
 ds-pokémon-spielen pokémon-spielen solo-spielen gba-spielen gba-pokémon-spielen mini-spielen plaza-spielen pokémonami-spielen pikachu-pack mewtu-pack glurak-pack garantie-pack triumphs-pack solgaleo-pack palkia-pack lunala-pack
 insel-pack festival-pack evoli-pack erlebnis-pack dialga-pack illumina-galette-stand galette-stand crêpes-stand café-stand tm-stand geheim-stellen schuppen-geschossen item-wünsche galaktik-zentrale galakti-zentrale pokémon-liebe
 coiffwaff-liebe viso-caster-liebe id-lotterie-gewinne devon-waren digda-waren vip-sitze vip-sitzen kampf-stadion-verband café-verband arenaleiter-würde pokémon-warte pokémon-macht deko-fliege traum-fresser pokémon-dichte pokémon-festen
 plaza-besuchen sprengstoff-fallen follower-zahlen pokémon-weisen pokémon-ködern giga-schmelze körper-ramme donphan-schlappe kangama-junges wailord-schau karate-vierer mega-checker aura-verlängerer z-biss""".split()
T = {w: w.rsplit('-', 1)[0] + '-' + LAST[w.rsplit('-', 1)[1]] for w in HYPH}
T.update(_d("""spezial-verteidig>spezial-verteidigung verteidig>verteidigung schnipp-schnapp>schnipp-schnapp ver-steck>versteck wett-bewerb>wettbewerb wettbe-werb>wettbewerb coolness-wettbe-werb>coolness-wettbewerb präsi-dent>präsident
 punk-weiß>punk-weiß slip-ons>slip-on johto-abenteuer-unterstütz>johto-abenteuer-unterstützung abenteuer-unterstütz>abenteuer-unterstützung
 joggingrunde>joggingrunde joggingrunden>joggingrunde ersteindrucksrunde>ersteindrucksrunde qualifikationshoffnungsrunde>qualifikationshoffnungsrunde fluffmatte>fluffmatte hackattacken>hackattacke kampflegenden>kampflegende
 seychellen>seychellen randale>randale achterbahnfahrt>achterbahnfahrt colosseen>colosseum seelenfrieden>seelenfrieden schocker>schocker rumdüsen>rumdüsen
 vorstandsvorsitzende>vorstandsvorsitzender wüstenreisenden>wüstenreisender hochzeitsreisende>hochzeitsreisender büroangestellte>büroangestellter neuangestellten>neuangestellter bambussprossen>bambussprosse
 geliebten>geliebt geliebte>geliebt geliebter>geliebt geliebtes>geliebt geliebtem>geliebt jugendliche>jugendlich jugendlichen>jugendlich jugendlicher>jugendlich jugendliches>jugendlich jugendlichem>jugendlich
 unteren>unterer untere>unterer untersten>unterer unterste>unterer unterer>unterer unteres>unterer unterem>unterer hinteren>hinterer hintere>hinterer hintersten>hinterer hinterste>hinterer hinterer>hinterer hinteres>hinterer hinterem>hinterer
 telekinetischer>telekinetisch telekinetische>telekinetisch vergrabene>vergraben regelmäßige>regelmäßig feierlichen>feierlich gestandene>gestanden vorhandene>vorhanden unreinen>unrein kälteempfindliche>kälteempfindlich hölzernen>hölzern
 hasserfüllte>hasserfüllt gegebene>gegeben felsenharte>felsenhart einäugige>einäugig eingetragene>eintragen diagonalen>diagonal zugewiesene>zuweisen zerrissene>zerreißen verkopfte>verkopft unangemessenen>unangemessen temporäre>temporär
 siegreichen>siegreich poppige>poppig marineblaue>marineblau kostenfreie>kostenfrei hauseigener>hauseigen hauseigenes>hauseigen einheimischer>einheimisch detailverliebte>detailverliebt bemitleidenswerten>bemitleidenswert beiger>beige
 bedürftiger>bedürftig allumfassende>allumfassend allerliebster>allerliebst zartbesaitete>zartbesaitet neugestaltete>neugestalten ergrauter>ergrauen dagewesenes>dagewesen begnadetem>begnadet unbekannter>unbekannt schuldigen>schuldig
 sterbliche>sterblich anwesende>anwesend astrologischen>astrologisch glanzvolle>glanzvoll dominikanische>dominikanisch zentralafrikanische>zentralafrikanisch kanarische>kanarisch meistgewählte>meistgewählt
 daß>dass flußabwärts>flussabwärts grundriss>grundriss grundrisse>grundriss erdrissen>erdriss galarnüssen>galarnuss erinnerungsschnappschüsse>erinnerungsschnappschuss hyperkrasses>hyperkrass
 reisszahn>reißzahn süüüss>süß grosslinse>großlinse grosswurzel>großwurzel rankfüsser>rankfüßer spasskanone>spaßkanone grossbrand>großbrand heissbrocken>heißbrocken flossbrunn>floßbrunn fleiss-band>fleiß-band weiss-orb>weiß-orb
 heiss-orb>heiß-orb müssig-pokémon>müßig-pokémon reisszahn-pokémon>reißzahn-pokémon eisenfuss-pokémon>eisenfuß-pokémon"""))
for w in MAP:                                  # plurals of compounds, by their last part
    for a, b in _d("""bänder>band bändern>band boxen>box zähne>zahn module>modul modulen>modul pins>pin boni>bonus gräber>grab modi>modus klauen>klaue schuppen>schuppe amulette>amulett effekten>effekt eindrücke>eindruck venen>vene tipps>tipp
      felder>feld erze>erz bäume>baum töne>ton stäbe>stab aromen>aroma typen>typ räume>raum veteranen>veteran kurse>kurs tunneln>tunnel sportarten>sportart wände>wand gründen>grund stops>stop türme>turm köche>koch regale>regal geschosse>geschoss
      büscheln>büschel gewächse>gewächs matches>match arbeiten>arbeit bauteile>bauteil margen>marge schwimmern>schwimmer seen>see wogen>woge pilze>pilz tagen>tag bände>band ventilatoren>ventilator bögen>bogen pläne>plan abschlüsse>abschluss buchs>buch""").items():
        if len(w) > len(a) + 2 and w.endswith(a) and w not in T and w in set("""wahlbänder muskelbänder münzamulette machtbänder knurspboxen abysszähne klammerbänder ovalpins aprikokoboxen gefriermodule flammenmodule blitzmodule aquamodule schillerpins schutzbänder machobänder machobändern
          fokusbänder anmeldeboni zeichenpins superfangpins baugräber sandgräber kampfmodi anordnungsmodi wettereffekten landschaftseindrücke halsvenen wohlfühltipps wilbirbäume warpfelder rüstungserze prunusbäume pirsifbäume maronbäume jonagobäume
          fragiabäume saftigapfelbäume aprikokobäume glitzerpins ultramarintöne perlbänder stromleiterstäbe schaltstromleiterstäbe kräuteraromen gegenstandstypen durchschnittstypen doppelkampfräume angelveteranen übungskurse untergrundtunneln
          teamsportarten steinziegelwände platzgründen pokéstops lederbändern schlummerbänder glücksbänder kürbislaternentürme knurspköche geschirrregale gebietsboni forschungsboni eventboni erfolgsboni eisgeschosse feuergeschosse blumenbüscheln
          audiomodule audiomodulen sprachmodulen ortungsmodule algengewächse moosgewächse tennismatches stadtentwicklungsarbeiten setbauteile profitmargen profischwimmern magmaseen liebeswogen kicherpilze inselwanderschaftstagen buchbände
          blätterventilatoren bewertungsbögen berichtsbögen abrisspläne purpurbuchs karmesinbuchs scharfklauen flinkklauen griffklauen herzschuppen schönschuppen schwanzschuppen""".split()):
            T[w] = w[:-len(a)] + b
    if w.endswith('-abschlüsse'): T[w] = w[:-len('abschlüsse')] + 'abschluss'
rows = {r['form']: r for r in csv.DictReader(open(P, encoding='utf-8'), delimiter='\t')}
n = 0
for w, l in T.items():
    if w not in MAP: continue
    if MAP[w] == l: continue
    old = rows.get(w); rows[w] = {'form': w, 'counts_as': l, 'forms_py': old['forms_py'] if old else MAP[w], 'reason': 'by hand, compounds', 'uses': old['uses'] if old else ''}; n += 1
print('changed', n, 'not in the base', [w for w in T if w not in MAP])
if '-n' not in sys.argv:
    with open(P, 'w', encoding='utf-8', newline='') as fh:
        wr = csv.DictWriter(fh, ['form', 'counts_as', 'forms_py', 'reason', 'uses'], delimiter='\t', lineterminator='\n'); wr.writeheader()
        for r in rows.values(): wr.writerow(r)
