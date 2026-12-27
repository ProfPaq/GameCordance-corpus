"""German: dictionary forms the lemmatizer (forms.py) gets wrong or leaves inflected; proposals for review."""
import sys, os, pickle, collections, random, csv, gzip, re, functools
sys.path.insert(0,'.'); sys.path.insert(0,'/home/claude/profpaq/gamecordance-corpus/tools/pokecorpus_base')
os.environ.setdefault('BASE_BUILD','/home/claude/base/build2')
from lex import *
import config as C, forms as FM, latin_fixes as LF
from HanTa import HanoverTagger as ht
T=ht.HanoverTagger('morphmodel_ger.pgz')
an=functools.lru_cache(None)(lambda w: (lambda r: (r[0].lower(), r[1]))(T.analyze(w)))
raw_lk=j('de_lemma_lookup.json.gz')
DN,DL,LEMN,LEML={},{},set(),set()
for k,v in raw_lk.items():
    v=v if isinstance(v,str) else v[0]
    (DN if k[:1].isupper() else DL)[k.lower()]=v.lower()
    (LEMN if v[:1].isupper() else LEML).add(v.lower())
for bad in ('blätter','marke','schaltet','spannt','schreit','verdient'): DN.pop(bad,None); DL.pop(bad,None)
DN.update({'blätter':'blatt','blättern':'blatt'})
V,CAP=None,None
G=gc('de'); FUNC=set()
for r in csv.DictReader(open('/home/claude/gc/general_corpus_de.tsv',encoding='utf-8'),delimiter='\t'):
    if r['function_word']=='yes': FUNC.add(r['word'])
PLURAL={'daten','kosten','leute','eltern','ferien','geschwister','möbel','trümmer','spesen'}
SHORT={'art','weg','tor','ort','rad','hut','tee','see','eis','tag','not','tür','bar','los','arm','ohr','kuh','fee','typ','bus','uhr','zug','amt','rat','box','fan','gas','öl','ei','bau','müll','reh','mut','rot','blau','lila','ast','sud','erz'}
ADJSUF=re.compile(r'(?:ig|lich|isch|bar|sam|haft|los|end|voll|reich|arm|frei|artig|förmig|farben|fähig|mäßig|wertig|stark|schwach|hoch|tief|breit|lang|dick|groß|klein|rot|blau|grün|gelb|weiß|schwarz|braun|grau|rosa|hell|dunkel|warm|kalt|heiß|hart|weich|fest|schwer|leicht|schnell|alt|jung|neu|gut|schlecht|gleich|eckig|äugig|beinig|ell|al|iv|är|ös|ant|ent|abel|ibel|iert|erer|ern|ßt|kt|tzt|elt|ert|cht|gen|men|sen|ßen|ten|den|ben|nen|ren|len|fen)$')
PRE='ab an auf aus bei dar durch ein empor entgegen entlang fest fort gegen her herab heran herauf heraus herbei herein herum herunter hervor hin hinab hinauf hinaus hinein hinter hinterher hinunter hinüber hinweg hinzu los mit nach nieder rauf raus rein rüber rum runter über um unter vor voran voraus vorbei vorwärts rückwärts vorüber weg weiter wieder zu zurück zusammen ver zer be ent er miss umher davon dahin daher dran drauf drauflos drin auseinander aneinander aufeinander ineinander durcheinander gegeneinander miteinander übereinander bereit kaputt frei hoch tot voll teil statt wahr klar still warm heim zurecht zuvor dazu dagegen hierher dabei daneben umeinander nahe lahm offen gern gerne lieb kennen fern gut schlecht schief schwer leicht fertig bekannt heil sauber trocken wach breit platt gleich da hier dort'.split()
PRESET=set(PRE)
SS_RX=re.compile(r'(?<=[aeiouäöüy])ß')
def known_n(w): return w in LEMN
def known_l(w): return w in LEML
PAIRS={'maße','masse','buße','busse','floß','floss','flosse','flöße','ruß','russ','muße','musse','fuße','büßen','massen','maßen','bussen','büße','ass','aß','asse','aße','schoß','schoss','schoße','schösse','brass','braß','fließig','fass'}
PROB=pickle.load(open('/home/claude/base/variants/de_prob.pkl','rb'))   # log probability in present-day web text (spacy-lookups-data)
def pr(w): return PROB.get(w,-30.0)
def inlist(t): return t in LEMN or t in LEML or t in DN or t in DL
@functools.lru_cache(None)
def newspell(w):
    """old spelling -> present-day spelling: schuß -> schuss, strasse -> straße. Direction by present-day web text, not by
    the general corpus, whose books are largely in the old spelling. A rare compound follows its last part."""
    if w in PAIRS or not ('ß' in w or 'ss' in w): return w
    if 'ß' in w and re.search(r'(?:ie|ei|au|eu|äu)ß',w) and not w.startswith(('auße','außt','voraußeh','voraußet')): return w     # ß stays behind a diphthong
    x=(w.replace('ß','ss') if 'ß' in w else w.replace('ss','ß'))
    if x in PAIRS: return w
    if max(pr(w),pr(x))>-14: return x if pr(x)>pr(w) else w
    for i in range(1,len(w)-2):
        t,p=w[i:],w[:i]
        if 'ß' not in t and 'ss' not in t: break
        if t in PAIRS: return w
        if t.startswith('s') and p.endswith(('ung','heit','keit','ion','tät','schaft','ling','um')): continue      # Erweiterung-s-pass
        y=t.replace('ß','ss') if 'ß' in t else t.replace('ss','ß')
        if y in PAIRS: return w
        if len(t)>=4 and (inlist(t) or inlist(y)) and max(pr(t),pr(y))>-16.5 and (known_first(p) or len(p)<=4):
            return p+(y if pr(y)>pr(t) else t)
    if max(pr(w),pr(x))>-30 and (inlist(w) or inlist(x)): return x if pr(x)>pr(w) else w
    return w
@functools.lru_cache(None)
def known_first(p):
    if len(p)<3: return p in ('ei','öl','uv')
    for q in (p,)+tuple(p[:-len(x)] for x in ('s','n','en','es','er','e','ens','ns') if p.endswith(x)):
        if len(q)>=3 and (q in LEMN or q in LEML or q in DN or q in DL or G.get(q,0)>=1 or q in PRESET): return True
        if len(q)>=3 and (q+'e' in LEMN or q+'en' in LEML): return True
    return False
def splits(w):
    """(first part, last part), longest last part first; splits whose first part is a word of its own come before the rest
    (Schrift|rolle, not Schrif|trolle)"""
    late=[]
    for i in range(2,len(w)-1):
        s,p=w[i:],w[:i]
        if len(s)<4 and s not in SHORT: break
        if known_first(p): yield p,s
        elif len(s)>=6 and len(p)>=3: late.append((p,s))
    yield from late
@functools.lru_cache(None)
def isdict(w, cap=None):
    """Is w a dictionary form: in the list, or a compound of a listed last part?"""
    if (cap is not False and w in LEMN) or (cap is not True and w in LEML): return True
    return any((cap is not False and s in LEMN) or (cap is not True and s in LEML) for p,s in splits(w))
ADV={'deswegen','weswegen','stattdessen','währenddessen','insbesondere','indessen','infolgedessen','alleine','zusammen','zumeist','zugrunde','zumute','zuhause','vonstatten','spaßeshalber','anstandshalber','sicherheitshalber','allerdings','jammerschade','offenbar','äußerst','schade','einst','näher','ferner','öde','rege','meinereiner','deinereiner','folgendermaßen','einigermaßen','gewissermaßen','halbwegs','beinahe','beizeiten','hierzulande','ausnahmsweise','ohnedies','indes','unterdessen','dessen','wessen','mittlerweile','derweile','wohlgemerkt','willkommen','willens','rücklings','wehe','nahe','heute','heutzutage','gestern','morgen','abende','quitt','bestens','wärmstens','höchstens','mindestens','meistens','wenigstens','erstens','zweitens','drittens','spätestens','frühestens','strengstens','schnellstens','ehestens','nachts','tags','abends','morgens','vormittags','nachmittags','mittags','sonntags','montags','dienstags','mittwochs','donnerstags','freitags','samstags','kopfüber','kieloben','nichtsahnend','dieserdiese','derdiejenige','istsind','einereine','dreimal','selbst','selber','innerhalb','außerhalb','oberhalb','unterhalb','often'}
# pairs settled by hand (12-26), after reading the word list's proposals: raw form -> dictionary form
HAND={'stehengeblieben':'stehenbleiben','hiergeblieben':'hierbleiben','kopfranken':'kopfranke','häuserklüften':'häuserkluft','gegenwart':'gegenwart','missbrauch':'missbrauch','reichweite':'reichweite','reichweiten':'reichweite','resorte':'resort','windeseile':'windeseile','donnergetöse':'donnergetöse','vulkangetöse':'vulkangetöse',
 'recht':'recht','rechte':'recht','ausschalten':'ausschalten','ausschaltest':'ausschalten','ausschaltet':'ausschalten','ausgeschaltet':'ausschalten','ausgeschaltetem':'ausschalten',
 'gedacht':'denken','dachtest':'denken','dacht':'denken','dachtet':'denken','süß':'süß','süße':'süß','tolle':'toll','liebsten':'lieb','weiche':'weich','feuchte':'feucht','kühle':'kühl','kranke':'krank','faule':'faul','fixe':'fix',
 'wütend':'wütend','heiter':'heiter','gegessen':'essen','gegessenen':'essen','atmen':'atmen','eilen':'eilen','färben':'färben','waschen':'waschen','rütteln':'rütteln','biegen':'biegen','gebogen':'biegen','gebogene':'biegen','gebogenen':'biegen','brennend':'brennen',
 'gelangt':'gelangen','gelangte':'gelangen','gelangten':'gelangen','haust':'hausen','gestanden':'stehen','gerannt':'rennen','geschworen':'schwören','schworen':'schwören','schwor':'schwören','gewogen':'wiegen','wogt':'wogen','wogte':'wogen','speist':'speisen','saust':'sausen',
 'gebetet':'beten','gedankt':'danken','knickst':'knicksen','zwängen':'zwängen','geduldet':'dulden','hinterhergeschwommen':'hinterherschwimmen','weißt':'wissen','weißte':'wissen','zweit':'zweit','dritten':'dritter','dritter':'dritter','drittes':'dritter','drittem':'dritter','dritte':'dritter',
 'letzter':'letzter','letztes':'letzter','letztem':'letzter','letzte':'letzter','letzten':'letzter','nächste':'nächster','nächsten':'nächster','nächster':'nächster','nächstes':'nächster','nächstem':'nächster','nächst':'nächster',
 'anderen':'anderer','andere':'anderer','anderes':'anderer','anderem':'anderer','anderer':'anderer','sämtlichen':'sämtlicher','sämtliche':'sämtlicher','sämtliches':'sämtlicher','schlicht':'schlicht','schlichte':'schlicht','düster':'düster','düstere':'düster','düsteren':'düster',
 'aussehend':'aussehen','aussehende':'aussehen','aussehenden':'aussehen','aussehender':'aussehen','aussehendes':'aussehen','ausgesehen':'aussehen','vorausgesehen':'voraussehen','voraussehen':'voraussehen','vorausszusehen':'voraussehen','vorauszusehen':'voraussehen','voraussieht':'voraussehen','voraussah':'voraussehen','voraussetzte':'voraussetzen','voraussetzt':'voraussetzen',
 'minder':'minder','muntere':'munter','gekrochen':'kriechen','viert':'viert','fünft':'fünft','siebten':'siebter','siebte':'siebter','siebter':'siebter','siebtes':'siebter','stähle':'stählen','verdutzte':'verdutzt','kessen':'kess','lange':'lang','anderthalb':'anderthalb',
 'seit':'seit','set':'set','sets':'set','sport':'sport','jet':'jet','jets':'jet','gast':'gast','gerücht':'gerücht','papier':'papier','markt':'markt','kammer':'kammer','rost':'rost','west':'west','westen':'westen','christopher':'christopher','volker':'volker','indien':'indien','fratze':'fratze','former':'former','ungarn':'ungarn',
 'luke':'luke','flinte':'flinte','ikone':'ikone','hecke':'hecke','abt':'abt','spanne':'spanne','spaten':'spaten','bissen':'bissen','posten':'posten','fetzen':'fetzen','ballen':'ballen','recke':'recke','vorfahrt':'vorfahrt','gesamt':'gesamt','tapete':'tapete','klumpen':'klumpen','tropfen':'tropfen','dinosaurier':'dinosaurier','jochen':'jochen','kapsel':'kapsel','anker':'anker','donner':'donner','butter':'butter',
 'ranke':'ranke','quelle':'quelle','kitten':'kitten','bestes':'gut','bestesten':'gut','besonderes':'besonderer','besondere':'besonderer','besonderen':'besonderer','besonderem':'besonderer','besonderer':'besonderer','äußeres':'äußerer','äußere':'äußerer','äußeren':'äußerer','äußerer':'äußerer','äußerem':'äußerer','äußersten':'äußerst','äußerste':'äußerst',
 'patsche':'patsche','klaue':'klaue','klauen':None,'trank':'trank','wicht':'wicht','mime':'mime','floß':'floß','schramme':'schramme','geraden':'gerade','pellet':'pellet','holder':'holder','laß':'lassen','frißt':'fressen','ißt':'essen','mußt':'müssen','wußte':'wissen','wußtest':'wissen','rauhe':'rau','rauh':'rau','rauhen':'rau','rauher':'rau',
 'gebissen':'beißen','geboten':'bieten','gefahren':'fahren','gegossen':'gießen','eingegossen':'eingießen','angegossen':'angießen','hingerissen':'hinreißen','mitgerissen':'mitreißen','aufgerissen':'aufreißen','eingerissen':'einreißen','weggerissen':'wegreißen','losgerissen':'losreißen','ausgerissen':'ausreißen','niedergerissen':'niederreißen','entrissen':'entreißen','entriss':'entreißen','gerissen':'reißen',
 'geschmissen':'schmeißen','hingeschmissen':'hinschmeißen','weggeschmissen':'wegschmeißen','aufgeschmissen':'aufgeschmissen','gesprossen':'sprießen','spross':'sprießen','floss':'fließen','durchfloss':'durchfließen','goss':'gießen','genoss':'genießen','hinausgeschossen':'hinausschießen','ausgeschossen':'ausschießen','herausgeschossen':'herausschießen',
 'plangemäß':'plangemäß','geschehens':'geschehen','paare':'paar','paaren':'paar','hunderten':'hundert','hunderte':'hundert','tausenden':'tausend','tausende':'tausend','zehntausende':'zehntausend','hunderttausende':'hunderttausend','kürzeren':'kurz','kürzere':'kurz','wochenende':'wochenende','wochenenden':'wochenende','unterschätze':'unterschätzen',
 'unverwandt':'unverwandt','heut':'heute','entzwei':'entzwei','kucke':'gucken','kuckt':'gucken','kuck':'gucken','verkuckt':'vergucken','flitterwochen':'flitterwochen','kleindachs':'kleindachs','weltbeste':'weltbester','weltbesten':'weltbester','folgendes':'folgend','folgende':'folgend','folgenden':'folgend','folgender':'folgend','folgendem':'folgend',
 'jemandes':'jemand','jemands':'jemand','niemandes':'niemand','schafft':'schaffen','offensivweste':'offensivweste','photosynthese':'fotosynthese','gene':'gen','genen':'gen','grips':'grips','erwachsener':'erwachsener','erwachsene':'erwachsener','erwachsenen':'erwachsener','angestellter':'angestellter','angestellte':'angestellter','angestellten':'angestellter','geliebte':'geliebter','geliebter':'geliebter','geliebten':'geliebter','lauer':'lauer','meistere':'meistern','inzwischen':'inzwischen','dazwischen':'dazwischen','teilweise':'teilweise','detaillierte':'detailliert','detaillierten':'detailliert','detailliert':'detailliert','namenbewerter':'namenbewerter','allerfeinsten':'allerfein','rische':'rische','rischen':'rischen','mach':'machen','schau':'schauen','such':'suchen','dreh':'drehen','hol':'holen','spring':'springen','red':'reden','nutz':'nutzen','pack':'packen','spar':'sparen','stör':'stören','tu':'tun','verlass':'verlassen','vorfahren':'vorfahr','gelernt':'lernen','purpurnen':'purpurn','purpurne':'purpurn','purpurner':'purpurn','wussteste':'wissen','gepiesackte':'piesacken','gepiesackt':'piesacken','befindliche':'befindlich','befindlichen':'befindlich','befindlicher':'befindlich','befindliches':'befindlich','entfesselten':'entfesseln','anerkannte':'anerkennen','strasse':'straße','trainere':'trainer','gegnere':'gegner'}
NEW=set()
PLNOUN=set('schweifen vorfahren bergen tagen formen zielen reichen strahlen feinden scharen tischen fischen blitzen winden weisen sinnen schmerzen nerven betten werten schichten bahnen kreisen gestalten pflichten zweigen fristen giften booten lasten teilen boxen antworten berichten gebieten schrecken stiften wetten preisen'.split())
BADLAST={'dessen','ungen','innen','ender','sten','enden','elchen'}
BADADJ=('samen','zwischen','weise','elle','elles','dale','ative','close','ender','enter','bewerter','zustellen','schuldige','serpente','dente','virtuale','italiane')
SKIPV={'stählen','schnippeln','euresgleichen','deinesgleichen','wohlgesinnt','zugetan','gesinnt','befugt','hineingeraten','durcheinandergeraten','reingeraten','hingelangen','gerett','festgenagelotzt','gegelöscht','ausgätauscht','weichgezeichnet','vertan','vertun','superklasse','megaklasse','hallöle','spinne','eig','reini','ablie','aufi','verlie','verschi','gegrindet','iest','heut','entzwei','kusch','überreife','deplatziert','übernächtigt','gewandet'}
KEEPOLD=set('härtetest wogen abhänge zurufe durchreise schufte feinschliff zugaben belange schlitze stütze bisse stiele spieße reime schreie flöße weiterreise log bleue unterschlüpfe'.split())
SKIPN={'purpurnen','arcanine','marlene','versione','celeste','musicale','scorpione','britzeln','malwine','nebulan','picknickern','rumpeln','schmetterer','siebener','wussteste','commandern','virtuale'}
NOGEN={'schmackes','lasheras','deschamps','nicholas','salvatores','pinchores','kneifcorps','kies','cosmos','nicolas','lucas','evans','jules','corps','vegas','laurens','blues','santos','mons','series','gladis','pats','paps','hicks','vereinigtes','selbes','ellis','wales','mais','guts','garden','arcanine','thomas','andreas','wales','jeans','hills','wcs','franz','news','champions','mars','kosmos','alias','remis','hannes','esches','gratis','atlas','pathos','chaos','logos','ethos','campus','bonus','zeus','venus','lars','jens','hans','max','felix','klaus','niklas','lukas','tobias','matthias','elias','jonas','jonathans','hops','kawumms','bumms','rumms','schwupps','nichts','stets','abseits','jenseits','diesseits','bereits','rechts','links','klaus','agnes','ines','doris','iris','boris','reis','eis','preis','kreis','gleis','beweis','ausweis','hinweis','verweis','kreuzas','ass','bass','besties','cherens'}
def base_adj(w):
    """inflected adjective or participle -> uninflected form, None if w is no such form"""
    for e in ('en','em','er','es','e'):
        if w.endswith(e) and len(w)-len(e)>=3:
            st=w[:-len(e)]
            for t in (st,)+((st[:-3],) if st.endswith('est') else ())+((st[:-2],) if st.endswith('st') else ())+((st[:-2],) if st.endswith('er') else ()):
                if t in LEML and (DL.get(t+'e')==t or DL.get(t+'en')==t): return t
    return None
SUF_ADJ=re.compile(r'(?:ig|lich|isch|bar|sam|haft|los|förmig|artig|farben|ähnlich|end|reich|voll|arm|frei|fähig|mäßig|wertig|fest|hart|weich|stark|schwach|schwer|groß|klein|lang|breit|dick|dünn|tief|hoch|schnell|schön|rot|blau|grün|gelb|weiß|schwarz|braun|grau|lila|rosa|orange|bunt|dunkel|hell|warm|kalt|heiß|nass|trocken|süß|sauer|scharf|spitz|rund|eckig|äugig|beinig|jährig|tägig|stündig|minütig|ell|al|iv|är|ös|ant|ent|abel|ibel|iert|sicher|bereit|echt|schlau|klug|dumm|alt|jung|neu|leer|wert|gleich|gebunden|gebacken|verlesen|geladen|umwoben|gespickt|bedingt|berechtigt|entwickelt|frisch|matt|glatt|zart|bitter|bequem|gefroren|scheu|treu|teuer|sauber|locker|lecker|clever|stachelig|blond)$')
def strip_suf(w):
    for e in ('en','em','er','es','e'):
        if w.endswith(e) and len(w)-len(e)>=4:
            st=w[:-len(e)]
            for t in (st,)+((st[:-3],) if st.endswith('est') else ())+((st[:-2],) if st.endswith('st') else ())+((st[:-2],) if st.endswith('er') else ()):
                if SUF_ADJ.search(t): return t
    return None
LASTN={}
for _x in """halle runde rolle schale schranke spitze platte matte falle bande spalte marke watte wehe reise frische stille folge böe schnitte eile getöse ebene legende fahrt
 kapsel weite protz wart blase gabe kitzel sage weiß kuppel ware locke ferkel samt bummel lade streifen karre nabel lehne steiger bremse laken fliege becher fächer rede bügel
 verleih muffel kippe flegel kolben kegel gärtner brauch plane tolle lumpen schmiede schütze leere igel knüppel barren alter korken junge schrecken süße orden amt rate klasse
 linse kiste stange kante ecke kohorte feste asche flasche tasche masche nische suche sprache wiege waage klage frage lage trage wache rache lache""".split(): LASTN[_x]=_x
LASTN.update({m:m for m in ('laden','kasten','lappen','faden','frieden','garten','wagen','haken','knoten','schatten')}); LASTN.update({'drachen':'drache','kästen':'kasten','läden':'laden','fäden':'faden','gärten':'garten','splittern':'splitter','aufstiege':'aufstieg','aufstiegen':'aufstieg','grüne':'grün','violette':'violett','violetter':'violett','violetten':'violett','graue':'grau','scharfe':'scharf','scharfen':'scharf','leckere':'lecker','leckeren':'lecker','schmucke':'schmuck','felsen':'fels','legenden':'legende','vorsitzende':'vorsitzender','vorsitzenden':'vorsitzender','fossilien':'fossil','taschen':'tasche','hallen':'halle','runden':'runde','spitzen':'spitze','platten':'platte','matten':'matte','marken':'marke','ebenen':'ebene','gaben':'gabe','waren':'ware','wünsche':'wunsch','glieder':'glied','rufe':'ruf','ausweise':'ausweis','genossen':'genosse','jungen':'junge','reifen':'reifen',
 'bedeckte':'bedeckt','bedeckten':'bedeckt','begeisterte':'begeistert','begeisterten':'begeistert','vermählte':'vermählt','organisierte':'organisiert','beauftragte':'beauftragter','sterbliche':'sterblicher','kurze':'kurz','braune':'braun','farbige':'farbig','heiße':'heiß','weiche':'weich','sichere':'sicher','grünen':'grün','blauen':'blau','fächern':'fächer','angestellten':'angestellter','flaschen':'flasche','raten':'rate','kohorten':'kohorte','schmieden':'schmiede','schützen':'schütze','fliegen':'fliege','kippen':'kippe','sagen':'sage','karren':'karre','innere':'inneres','inneren':'inneres'})
# masculine nouns in -en that also look like a plural or a verb: Laden, Kasten
MASC_N=set('''laden kasten lappen faden frieden garten wagen haken balken boden bogen graben hafen kragen kuchen magen ofen rahmen regen samen schatten schinken spaten streifen tropfen zapfen brunnen daumen gaumen karpfen knochen knoten
 kolben nacken posten rachen rasen rücken schaden schlitten schuppen segen reifen barren ballen klumpen riemen stollen wecken westen osten süden norden schrecken korken lumpen felsen fetzen besen grauen'''.split())
# infinitives used as nouns, as last parts: Kräftemessen, Kartenlesen
INFLAST=set('messen lesen backen steigen speichern halten gewinnen spritzen schleudern hacken arbeiten tragen blocken essen trinken fangen reiten fahren gehen laufen springen spielen sammeln kochen waschen schwimmen tauchen fliegen klettern tauschen züchten nehmen geben setzen legen stehen sitzen liegen'.split())
# whole words the last part would mislead (names; infinitives used as nouns)
SELF=set("""teamorden phantomorden donnergrollen rumrollen herumsitzen sumoringen fangenspielen versteckenspielen gitarrespielen nasenbluten plattwalzen geldscheffeln wellenbrausen missfallen wiederschauen lustwandeln einhämmern runterschlucken
 herunterschlucken löffelbiegen bildermalen altvordern magengekrempel lothringen nikobaren michelle iribarren gallade konstanze barloche aprikorken stewart vonseiten chillaxen grodrive comprende paciente serpente serpiente atrayente
 envolvente valiente jende quakerle hehehehe ordnungsamt verkehrsamt standesamt neuangestellten zuversicht nachhause heemsbergen marco""".split())
def noun(w):
    if w in LEMN: return w
    if w in PLURAL: return w
    return DN.get(w)
def verb_or_adj(w):
    if w in LEML: return w
    return DL.get(w)
PRE2=PRESET|set('groß vorher leer voll nass platt weich blank daneben darunter darüber entlang drauflos fertig fort fern fest frei runter rüber rauf hierhin dorthin wiederauf hoch zurecht nieder herüber hinterher heim tot satt gut klein schön rund'.split())-{'be','ent','er','ver','zer','miss'}
PP_RX=re.compile(r'^(\w*?)ge(\w{2,}?)(t|en|n)$')
def pp(w):
    """participle -> its verb: 'gebissen' -> beißen, 'angequatscht' -> anquatschen (HanTa); behind a first part only when
    it is a verb's prefix (selbstverliebt, schreibgeschützt stay adjectives)"""
    h,tag=an(w)
    if tag!='VV(PP)' or h==w: return None
    h=newspell(h)
    if not h.endswith('n'): return None
    if h in LEML: return h
    m=PP_RX.match(w)
    if m:
        p,x=m.group(1),m.group(2)
        if p and p not in PRE2: return None
        if h.startswith(p+'ge'):                       # HanTa left the ge- in: ausgelutscht -> auslutschen
            r=w[len(p):]
            if r.endswith('n') and r in LEML: return None    # hineingeraten, dazugehören: infinitives
            h=p+x+('en' if m.group(3)=='t' and not x.endswith(('er','el')) else 'n' if m.group(3)=='t' else m.group(3))
        if w[len(p):].endswith('n') and w[len(p):] in LEML and an(w[len(p):])[1]!='VV(PP)': return None
        return h
    for p in sorted(PRE2,key=len,reverse=True):
        if w.startswith(p) and h.startswith(p) and len(p)>=2 and h[len(p):] in LEML and not (p=='hoch'): return h
    return None
def adj_base(w):
    """what the uninflected adjective or participle w counts under: its verb when it is an ordinary participle"""
    if w in LEML and DL.get(w,w)==w and not w.startswith('un'):
        o=F_.lemma(w)
        if o!=w and o in LEML: return newspell(o)        # as the lemmatizer files the participle (getroffen -> treffen)
        return newspell(w)
    if w.startswith('un'): return newspell(w)
    return pp(w) or newspell(w)
def isverb(x): return x.endswith('n') and x in LEML and an(x)[1].startswith('VV') 
def best(w, cap, old):
    """(form, reason) for the raw form w; reason None = nothing to change"""
    keep=(old,None)
    if w in HAND: return (HAND[w],'by hand') if HAND[w] and HAND[w]!=old else keep
    if old in FUNC or w in FUNC or w in LF.NAMES['de'] or w in ADV or len(w)<3: return keep
    w2=newspell(w)
    if w2!=w and w2 not in NEW:                                                   # an old spelling: as the new one
        NEW.add(w2); n,h=best(w2,cap,F_.lemma(w2) or w2); NEW.discard(w2)
        return (n,'ß/ss') if n!=old else keep
    old_n=newspell(old)
    sp=(old_n,'ß/ss') if old_n!=old else keep
    if re.search(r'(.)\1\1',w): return keep                                       # drawn out: spellings.py
    m=re.match(r'(\w{2,}st)e$',w)                                                 # haste, willste: verb + du
    if m and not cap or m and m.group(1) in DL and DL[m.group(1)].endswith('n') and w not in LEMN:
        v=DL.get(m.group(1))
        if v and v.endswith('n') and an(m.group(1))[1] in ('VV(FIN)','VM(FIN)','VA(FIN)') and base_adj(w) is None and w not in DL: return newspell(v),'verb + du'
    if cap:
        if w in PLURAL or old in PLURAL: return keep
        n=noun(w)
        if n:
            n=newspell(n)
            if old_n==n: return sp
            h,tag=an(w.capitalize())
            if w in LEMN and old_n in LEMN and w.endswith('er') and old_n+w[len(old_n):]==w and w[len(old_n):] in ('er','ler','iker','r') and tag=='NN': return newspell(w),'noun'
            if w in LEML and w.endswith('en') and old==w[:-2] and isverb(w) and w not in PLNOUN and (h.lower()==w or tag=='NNI'): return w,'infinitive'
            if old==w and w not in LEMN:
                if w in NOGEN or n=='gut' or w in ('verwandte','auguste','letzterer','deinesgleichen','euresgleichen'): return keep
                if n.endswith('e') and w==n+'n':
                    b=base_adj(w) or strip_suf(w)
                    if b: return adj_base(b),'adjective'
                return n,'noun form'
            return sp
        if old!=w and isdict(old_n) and not (isverb(old_n) or old_n.endswith('n') and isdict(old_n,False)): return sp
        b=base_adj(w)
        if b and old==w: return adj_base(b),'adjective'                            # etwas Schönes; Magischer Glanz
        l=verb_or_adj(w)
        if l and l!=w and G.get(w,0)<1 and w not in KEEPOLD: return newspell(l),'verb at the start of a sentence'
        if w.endswith('farben') or w.endswith(('chen','lein')) and an(w.capitalize())[0].lower()==w: return sp
        if w in SELF: return sp
        for p,s in splits(w):
            if s in BADLAST: continue
            if s in INFLAST and old==w: return sp
            if s in LASTN and old==w:
                c=newspell(p+LASTN[s]); return (c,'last part') if c!=old else keep
            hs={x for x in (DN.get(s),s if s in LEMN else None,F_.lemma(s) if DN.get(s) else None) if x and x in LEMN|{'tür','tat','arm'}}
            if not hs: continue
            if s in PLURAL: return sp
            if old!=w: return (newspell(w),'noun') if s in hs and s not in DN and (isverb(old_n) or isdict(old_n,False)) and not isdict(old_n,True) else sp
            nv=hs-{s} if s.endswith('n') and DN.get(s,s)!=s and DN[s] in hs and s in LEML and s not in MASC_N else hs       # Kapseln: the plural of Kapsel, not the verb
            h=max(nv or hs,key=lambda x:(G.get(x,0),x))
            if h.endswith('e') and s==h+'n' and h[:-1] in LEML and h[:-1] not in LEMN: h=adj_base(h[:-1])   # superscharfen
            c=newspell(p+h)
            return (c,'last part') if c!=old else keep
        if old!=w: return sp
        b=strip_suf(w)
        if b and an(w)[1].startswith('ADJ') and not w.endswith(BADADJ): return adj_base(b),'adjective'
        if w.endswith('s') and w not in NOGEN and not w.endswith(('ss','us')):
            for p,s in splits(w):
                if len(s)>=5 and known_first(p) and (s[:-1] in LEMN or V[s[:-1]]>=5 and CAP[s[:-1]]>=.5*V[s[:-1]]): return p+s[:-1],'-s'
        if w.endswith('s') and len(w)>=4 and w not in NOGEN and V[w[:-1]]>=2 and CAP[w[:-1]]>=.5*V[w[:-1]] and w[:-1] not in LEML and not w.endswith(('ss','us')): return w[:-1],'-s'
        h,tag=an(w.capitalize())
        if tag=='NN' and w not in SKIPN and h!=w and len(h)>=6 and w[:len(h)]==h and w[len(h):] in ('n','en','e','er','ern') and V[h]>=2: return h,'noun ending'
        return sp
    # ---- words written small
    b=base_adj(w)
    l=verb_or_adj(w)
    if l:
        l=newspell(l)
        if old_n==l: return sp
        if w in LEML and w.endswith('n') and old in (w[:-1],w[:-2]) and isverb(w) and not (old in LEML and DL.get(old+'e')==old): return w,'infinitive'
        if old==w or not isdict(old_n):
            if b: return adj_base(b),'adjective'
            if l.endswith('n') and l in LEML and l!='stehlen': return (l,'verb form') if w not in LEMN and w not in SKIPV and not w.startswith('hinzu') else keep
            return adj_base(l),'list'
        return sp
    if b and (old==w or not isdict(old_n)):
        a=adj_base(b); return (a,'adjective') if a!=old else keep
    if old!=w and isdict(old_n,False): return sp
    h,tag=an(w)
    if old==w and w.endswith('n') and (tag=='VV(INF)' or isverb(w)): return keep
    b=strip_suf(w)
    if b and not w.endswith(BADADJ) and not old.endswith('ieren') and (tag.startswith('ADJ') or SUF_ADJ.search(b).group() in ('ig','lich','isch','bar','sam','haft','los','förmig','artig','farben','ähnlich','end','voll')):
        a=adj_base(b); return (a,'adjective') if a!=old else keep
    v=pp(w) if w not in SKIPV else None
    if v and not w.startswith('un') and old==w: return v,'participle'
    for p,s in splits(w):
        if p=='un' or s in LEML and old==w: return keep
        l=verb_or_adj(s)
        if l and l!=s:
            c=newspell(p+l)
            if c==old: return keep
            if l.endswith('n') and not (p in PRESET or p[-2:]=='zu'): continue        # verbs only behind a verb's prefix
            if not l.endswith('n') and p in PRESET: continue
            return c,'last part'
    if w not in SKIPV and tag.startswith('VV') and h!=w and h.endswith('n') and isdict(newspell(h),False) and old in (w,h) and not w.startswith('un') and zipf(w,'fr')<3 and zipf(w,'es')<3 and zipf(w,'it')<3 and zipf(w,'en')<3.5: return newspell(h),'verb form'
    return sp
F_=None
def setup(vocab):
    global V,CAP,F_
    V,CAP=vocab[0],vocab[1]
    F_=forms()
def forms():
    cap_share={w:CAP[w]/V[w] for w in V}
    xl={k:v for k,v in LF.POST.items() if k not in FM.LEMMA_FIX['de']}
    return FM.Forms('de',cap_share=cap_share,vocab=V,names=LF.NAMES['de'],extra_lemma=xl,ing_rule=True)
if __name__=='__main__':
    setup(pickle.load(open(sys.argv[1],'rb'))); F=forms(); rows=[]
    for w,c in V.items():
        if '-' in w: continue
        old=F.lemma(w)
        if not old: continue
        if w=='klauen': continue
        new,how=best(w,CAP[w]/c>=.5,old)
        if new!=old: rows.append((w,old,new,how,c,round(G.get(old,0),2),round(G.get(new,0),2)))
    pickle.dump(rows,open('de_rows.pkl','wb'))
    st=collections.Counter(); su=collections.Counter()
    for r in rows: st[r[3]]+=1; su[r[3]]+=r[4]
    print([(k,v,su[k]) for k,v in st.most_common()])
